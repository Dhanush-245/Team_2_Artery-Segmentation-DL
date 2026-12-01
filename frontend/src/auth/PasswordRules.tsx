export const PASSWORD_RULES: { label: string; test: (value: string) => boolean }[] = [
  { label: "At least 12 characters", test: (value) => value.length >= 12 && value.length <= 128 },
  { label: "Starts with a capital letter", test: (value) => /^[A-Z]/.test(value) },
  { label: "Has a lowercase letter", test: (value) => /[a-z]/.test(value) },
  { label: "Has a number", test: (value) => /[0-9]/.test(value) },
  { label: "Has a special symbol (! @ # $ …)", test: (value) => /[^A-Za-z0-9]/.test(value) },
];

export const passwordMeetsRules = (value: string) => PASSWORD_RULES.every((rule) => rule.test(value));

/** Live checklist so people see what is still missing before they submit. */
export function PasswordRules({ value }: { value: string }) {
  return <ul className="wm-auth-help" aria-label="Password rules" style={{ listStyle: "none", padding: 0, margin: "0.25rem 0 0.5rem" }}>
    {PASSWORD_RULES.map((rule) => {
      const ok = rule.test(value);
      return <li key={rule.label} style={{ color: ok ? "var(--success, #15803d)" : undefined }}>{ok ? "✓" : "○"} {rule.label}</li>;
    })}
  </ul>;
}
