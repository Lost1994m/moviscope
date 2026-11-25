import { messages, type Locale } from "@/i18n/messages";
import { BrandLogo } from "@/components/brand-logo";

export function SiteFooter({ locale }: { locale: Locale }) {
  return (
    <footer className="site-footer">
      <span className="footer-legal">
        © {new Date().getFullYear()} <BrandLogo className="footer-brand-logo" />
      </span>
      <span>{messages[locale].tagline}</span>
    </footer>
  );
}
