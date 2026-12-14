import BrandLogo from '@icon/brand-logo.svg';
import type { JSX } from 'solid-js';

// The brand mark; it grows a little when the header logo link is hovered.
export function MacroMarkIcon(props: {
  style?: JSX.CSSProperties;
  class?: string;
}) {
  return (
    <BrandLogo
      aria-hidden="true"
      class={`brand-mark transition-[scale] duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] motion-reduce:transition-none [.base-header-logo:hover_&]:scale-110 ${props.class ?? ''}`}
      style={props.style}
    />
  );
}

/** The brand mark on its raised tile, heading sign-in and invite cards. */
export function MacroMarkTile() {
  return (
    <div
      aria-hidden="true"
      class="flex size-16 items-center justify-center rounded-[18px] text-ink"
      style={{
        background:
          'var(--onboarding-intro-background, linear-gradient(145deg, #171717, #090909 65%))',
        'box-shadow':
          'var(--onboarding-intro-shadow, inset .5px .5px 1px #ffffff1c, inset -.5px -.5px 1px #0008, 0 1px 1px #131313, 0 4px 10px #0005)',
      }}
    >
      <MacroMarkIcon class="size-8" />
    </div>
  );
}
