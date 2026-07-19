import { ShieldCheck } from "lucide-react";

interface LogoProps {
  /** Size of the icon in pixels. Default 32 (h-8 w-8). */
  size?: number;
  /** Show the "VeriLex AI" wordmark next to the icon. */
  showText?: boolean;
  className?: string;
}

/**
 * VeriLex AI logo mark. Rendered as an icon + wordmark so the app has
 * no dependency on an external/hosted image file.
 */
export default function Logo({ size = 32, showText = true, className = "" }: LogoProps) {
  return (
    <div className={`flex items-center gap-2 ${className}`}>
      <div
        className="flex items-center justify-center rounded-lg bg-primary text-primary-foreground"
        style={{ width: size, height: size }}
      >
        <ShieldCheck style={{ width: size * 0.6, height: size * 0.6 }} />
      </div>
      {showText && (
        <span className="font-bold text-lg text-foreground">VeriLex AI</span>
      )}
    </div>
  );
}
