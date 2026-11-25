export function BrandLogo({ className = "" }: { className?: string }) {
  return (
    <span className={`brand-logo ${className}`.trim()}>
      <span className="brand-movi">MOVI</span>
      <span className="brand-scope">SCOPE</span>
    </span>
  );
}
