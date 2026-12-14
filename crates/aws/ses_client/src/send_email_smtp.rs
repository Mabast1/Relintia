//! SMTP delivery: a plaintext local sink (Mailpit), or a real provider with
//! credentials and TLS on a self-hosted server.

use anyhow::{Context, Result, bail};
use lettre::message::Mailbox;
use lettre::message::header::ContentType;
use lettre::transport::smtp::authentication::Credentials;
use lettre::{Address, AsyncSmtpTransport, AsyncTransport, Message, Tokio1Executor};

#[cfg(test)]
mod test;

/// How the connection to the SMTP server is secured (`SMTP_TLS`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum SmtpSecurity {
    /// Plaintext, as Mailpit expects. The default.
    None,
    /// Upgrade a plaintext connection with STARTTLS (usually port 587).
    StartTls,
    /// TLS from the first byte (usually port 465).
    Tls,
}

impl SmtpSecurity {
    fn parse(value: &str) -> Result<Self> {
        match value.to_ascii_lowercase().as_str() {
            "none" => Ok(Self::None),
            "starttls" => Ok(Self::StartTls),
            "tls" => Ok(Self::Tls),
            other => bail!("SMTP_TLS must be none, starttls or tls, not '{other}'"),
        }
    }

    /// The port a provider listens on for this security mode.
    fn default_port(self) -> u16 {
        match self {
            Self::None => 1025,
            Self::StartTls => 587,
            Self::Tls => 465,
        }
    }
}

/// Where and how to send mail over SMTP.
#[derive(Clone)]
pub struct SmtpConfig {
    host: String,
    port: u16,
    credentials: Option<(String, String)>,
    security: SmtpSecurity,
}

impl std::fmt::Debug for SmtpConfig {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("SmtpConfig")
            .field("host", &self.host)
            .field("port", &self.port)
            .field("username", &self.credentials.as_ref().map(|(user, _)| user))
            .field("security", &self.security)
            .finish()
    }
}

impl SmtpConfig {
    /// Build from the `SMTP_*` env values. The port defaults to the one that
    /// goes with `security`; a username needs a password and TLS, so a real
    /// provider's credentials never cross the network in plaintext.
    pub fn new(
        host: String,
        port: Option<&str>,
        username: Option<String>,
        password: Option<String>,
        security: Option<&str>,
    ) -> Result<Self> {
        let security = security.map_or(Ok(SmtpSecurity::None), SmtpSecurity::parse)?;
        let port = match port {
            Some(port) => port
                .parse()
                .with_context(|| format!("SMTP_PORT '{port}' is not a port number"))?,
            None => security.default_port(),
        };
        let credentials = match (username, password) {
            (Some(username), Some(password)) => Some((username, password)),
            (None, None) => None,
            _ => bail!("SMTP_USERNAME and SMTP_PASSWORD must be set together"),
        };
        if credentials.is_some() && security == SmtpSecurity::None {
            bail!("SMTP credentials need SMTP_TLS=starttls or SMTP_TLS=tls");
        }
        Ok(Self {
            host,
            port,
            credentials,
            security,
        })
    }

    fn transport(&self) -> Result<AsyncSmtpTransport<Tokio1Executor>> {
        let builder = match self.security {
            SmtpSecurity::None => {
                AsyncSmtpTransport::<Tokio1Executor>::builder_dangerous(&self.host)
            }
            SmtpSecurity::StartTls => {
                AsyncSmtpTransport::<Tokio1Executor>::starttls_relay(&self.host)
                    .context("configuring STARTTLS")?
            }
            SmtpSecurity::Tls => AsyncSmtpTransport::<Tokio1Executor>::relay(&self.host)
                .context("configuring TLS")?,
        };
        let builder = builder.port(self.port);
        Ok(match &self.credentials {
            Some((username, password)) => builder
                .credentials(Credentials::new(username.clone(), password.clone()))
                .build(),
            None => builder.build(),
        })
    }
}

/// Send an HTML email over SMTP.
pub async fn send_email_smtp(
    config: &SmtpConfig,
    from_email: &str,
    to_email: &str,
    subject: &str,
    content: &str,
) -> Result<()> {
    let from = mailbox(from_email).context("parsing from address")?;
    let to = mailbox(to_email).context("parsing to address")?;

    let email = Message::builder()
        .from(from)
        .to(to)
        .subject(subject)
        .header(ContentType::TEXT_HTML)
        .body(content.to_string())
        .context("building SMTP message")?;

    config
        .transport()?
        .send(email)
        .await
        .context("sending via SMTP")?;
    Ok(())
}

fn mailbox(email: &str) -> Result<Mailbox> {
    let address: Address = email
        .parse()
        .with_context(|| format!("invalid email '{email}'"))?;
    Ok(Mailbox::new(None, address))
}
