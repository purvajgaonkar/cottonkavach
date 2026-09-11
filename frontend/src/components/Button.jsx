const VARIANTS = {
  primary:
    "bg-shield-900 text-cotton-50 hover:bg-shield-800 active:bg-shield-950 shadow-soft",
  secondary:
    "bg-transparent text-shield-900 border-2 border-shield-900 hover:bg-shield-100",
  turmeric:
    "bg-turmeric-500 text-shield-950 hover:bg-turmeric-400 shadow-soft",
  ghost: "bg-transparent text-shield-900 hover:bg-shield-100",
};

export default function Button({
  children,
  variant = "primary",
  className = "",
  as: Component = "button",
  ...props
}) {
  return (
    <Component
      className={`inline-flex items-center justify-center gap-2 rounded-xl2 px-6 py-4 text-base font-semibold
        transition-all duration-200 min-h-[52px] active:scale-[0.98]
        disabled:opacity-50 disabled:pointer-events-none
        ${VARIANTS[variant]} ${className}`}
      {...props}
    >
      {children}
    </Component>
  );
}
