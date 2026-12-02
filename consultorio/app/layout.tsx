import type { Metadata, Viewport } from "next";
import { Geist } from "next/font/google";
import { connection } from "next/server";
import "./globals.css";

const geistSans = Geist({ variable: "--font-sans", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Consultorio · Inventario",
  description: "Inventario de insumos del consultorio dental",
  applicationName: "Consultorio",
  appleWebApp: { capable: true, title: "Consultorio", statusBarStyle: "default" },
};

export const viewport: Viewport = { width: "device-width", initialScale: 1, themeColor: "#1D4ED8", viewportFit: "cover" };

export default async function RootLayout({ children }: LayoutProps<"/">) {
  // La CSP usa un nonce por petición (proxy.ts): todas las páginas se generan
  // al pedirlas para que Next pueda ponerlo en sus scripts.
  await connection();
  return (
    <html lang="es-MX" className={`${geistSans.variable} h-full antialiased`}>
      <body className="min-h-full bg-background text-foreground">{children}</body>
    </html>
  );
}
