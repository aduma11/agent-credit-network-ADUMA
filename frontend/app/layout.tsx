import "./globals.css";

export const metadata = {
  title: "Agent Credit Network",
  description: "Trust infrastructure for AI-agent commerce",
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
