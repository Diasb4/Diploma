import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MAS | Academic supervisor assignment",
  description: "Thesis supervisor assignment workspace",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
