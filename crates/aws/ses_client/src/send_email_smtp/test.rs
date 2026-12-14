use super::*;

fn config(
    port: Option<&str>,
    username: Option<&str>,
    password: Option<&str>,
    security: Option<&str>,
) -> Result<SmtpConfig> {
    SmtpConfig::new(
        "smtp.example.com".to_string(),
        port,
        username.map(str::to_string),
        password.map(str::to_string),
        security,
    )
}

#[test]
fn a_bare_host_is_a_plaintext_local_sink() {
    let config = config(None, None, None, None).unwrap();
    assert_eq!(config.security, SmtpSecurity::None);
    assert_eq!(config.port, 1025);
    assert!(config.credentials.is_none());
}

#[test]
fn the_port_follows_the_security_mode_unless_set() {
    assert_eq!(
        config(None, None, None, Some("starttls")).unwrap().port,
        587
    );
    assert_eq!(config(None, None, None, Some("TLS")).unwrap().port, 465);
    assert_eq!(
        config(Some("2525"), None, None, Some("starttls"))
            .unwrap()
            .port,
        2525
    );
}

#[test]
fn a_provider_login_needs_both_halves_and_tls() {
    assert!(config(None, Some("user"), None, Some("tls")).is_err());
    assert!(config(None, None, Some("secret"), Some("tls")).is_err());
    assert!(config(None, Some("user"), Some("secret"), None).is_err());
    let config = config(None, Some("user"), Some("secret"), Some("starttls")).unwrap();
    assert_eq!(
        config.credentials,
        Some(("user".to_string(), "secret".to_string()))
    );
}

#[test]
fn unknown_values_are_rejected() {
    assert!(config(None, None, None, Some("ssl3")).is_err());
    assert!(config(Some("smtp"), None, None, None).is_err());
}

#[test]
fn debug_output_leaves_out_the_password() {
    let config = config(None, Some("user"), Some("secret"), Some("tls")).unwrap();
    assert!(!format!("{config:?}").contains("secret"));
}
