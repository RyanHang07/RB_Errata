import type { Metadata } from "next";
import "./globals.css";
import { Nav } from "@/components/nav";

export const metadata: Metadata = {
  title: "rb_errata",
  description: "Riftbound rules answered as of a date, with versioned citations. Runs locally.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        {/* Linked, not next/font: next/font downloads at build time, and a
            build must not fail because a font host is unreachable. */}
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,500;1,6..72,500&family=IBM+Plex+Sans:wght@400;600&display=swap" />
      </head>
      <body>
        <Nav />
        {children}
        <footer>
          <div>
            Built by RyanHang07. Rulings in the question set are adapted from Riftbound FAQ by Christian &ldquo;Near&rdquo; Ivicevic, CC BY-SA 4.0.
            No Riot rule text appears on this site.
            <br />
            {/* Required verbatim by Riot's Legal Jibber Jabber (section 6) and the Riftbound Developer API Policy (Brand Integrity). */}
            rb_errata was created under Riot Games&apos; &ldquo;Legal Jibber Jabber&rdquo; policy using assets owned by Riot Games. Riot Games does not endorse or sponsor this project.
            <br />
            rb_errata isn&apos;t endorsed by Riot Games and doesn&apos;t reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
          </div>
        </footer>
      </body>
    </html>
  );
}
