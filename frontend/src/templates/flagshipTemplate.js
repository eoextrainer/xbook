export const FlagshipTemplate = {
  id: "eoex-flagship-v1",
  name: "EOEX Flagship Luxury Issue",
  pages: [
    {
      templateId: "front-cover-page",
      name: "Front cover",
      fields: [
        { id: "coverImage", label: "Cover image", kind: "image" },
        { id: "logo", label: "Logo", kind: "image" },
        { id: "title", label: "Issue title", kind: "text" },
        { id: "subtitle", label: "Subtitle", kind: "text" }
      ]
    },
    {
      templateId: "season-showcase",
      name: "Season's showcase event",
      fields: [
        { id: "heroImage", label: "Hero image", kind: "image" },
        { id: "title", label: "Title", kind: "text" },
        { id: "body", label: "Body", kind: "text" }
      ]
    },
    {
      templateId: "latest-trends",
      name: "Latest trends",
      fields: [
        { id: "heroImage", label: "Hero image", kind: "image" },
        { id: "title", label: "Title", kind: "text" },
        { id: "body", label: "Body", kind: "text" }
      ]
    },
    {
      templateId: "edito-conservative",
      name: "Latest styles (conservative)",
      fields: [
        { id: "portrait", label: "Portrait", kind: "image" },
        { id: "title", label: "Title", kind: "text" },
        { id: "body", label: "Body", kind: "text" }
      ]
    },
    {
      templateId: "edito-creative",
      name: "Latest styles (creative)",
      fields: [
        { id: "portrait", label: "Portrait", kind: "image" },
        { id: "title", label: "Title", kind: "text" },
        { id: "body", label: "Body", kind: "text" }
      ]
    },
    {
      templateId: "toc-left",
      name: "Table of contents (left)",
      fields: [
        { id: "showcaseTitle", label: "Section one title", kind: "text" },
        { id: "showcaseItems", label: "Showcase items", kind: "text" },
        { id: "eventsTitle", label: "Section two title", kind: "text" },
        { id: "eventsItems", label: "Events items", kind: "text" }
      ]
    },
    {
      templateId: "toc-right",
      name: "Table of contents (right)",
      fields: [
        { id: "designsTitle", label: "Section three title", kind: "text" },
        { id: "designsItems", label: "Design items", kind: "text" },
        { id: "portfolioTitle", label: "Section four title", kind: "text" },
        { id: "portfolioItems", label: "Portfolio items", kind: "text" }
      ]
    },
    {
      templateId: "showcase-cover",
      name: "Section one cover (SHOWCASE)",
      fields: [
        { id: "heroImage", label: "Hero image", kind: "image" },
        { id: "title", label: "Section title", kind: "text" },
        { id: "subtitle", label: "Subtitle", kind: "text" }
      ]
    },
    {
      templateId: "showcase-detail",
      name: "Section one detail (SHOWCASE)",
      fields: [
        { id: "body", label: "Intro text", kind: "text" },
        { id: "gallery", label: "Gallery image", kind: "image" }
      ]
    },
    {
      templateId: "events-cover",
      name: "Section two cover (EVENTS)",
      fields: [
        { id: "heroImage", label: "Hero image", kind: "image" },
        { id: "title", label: "Section title", kind: "text" },
        { id: "subtitle", label: "Subtitle", kind: "text" }
      ]
    },
    {
      templateId: "events-detail",
      name: "Section two detail (EVENTS)",
      fields: [
        { id: "body", label: "Intro text", kind: "text" },
        { id: "gallery", label: "Gallery image", kind: "image" }
      ]
    },
    {
      templateId: "designs-cover",
      name: "Section three cover (DESIGNS)",
      fields: [
        { id: "heroImage", label: "Hero image", kind: "image" },
        { id: "title", label: "Section title", kind: "text" },
        { id: "subtitle", label: "Subtitle", kind: "text" }
      ]
    },
    {
      templateId: "designs-detail",
      name: "Section three detail (DESIGNS)",
      fields: [
        { id: "body", label: "Intro text", kind: "text" },
        { id: "gallery", label: "Gallery image", kind: "image" }
      ]
    },
    {
      templateId: "portfolio-cover",
      name: "Section four cover (PORTFOLIO)",
      fields: [
        { id: "heroImage", label: "Hero image", kind: "image" },
        { id: "title", label: "Section title", kind: "text" },
        { id: "subtitle", label: "Subtitle", kind: "text" }
      ]
    },
    {
      templateId: "portfolio-detail",
      name: "Section four detail (PORTFOLIO)",
      fields: [
        { id: "body", label: "Intro text", kind: "text" },
        { id: "gallery", label: "Gallery image", kind: "image" }
      ]
    },
    {
      templateId: "collab-left",
      name: "Collaborations (left)",
      fields: [
        { id: "collabRows", label: "Rows 1–4", kind: "text" }
      ]
    },
    {
      templateId: "collab-right",
      name: "Collaborations (right)",
      fields: [
        { id: "collabRows", label: "Rows 1–4", kind: "text" }
      ]
    },
    {
      templateId: "sponsors-left",
      name: "Sponsors (left)",
      fields: [
        { id: "sponsorRows", label: "Sponsors 1–4", kind: "text" }
      ]
    },
    {
      templateId: "sponsors-right",
      name: "Sponsors (right)",
      fields: [
        { id: "sponsorRows", label: "Sponsors 1–4", kind: "text" }
      ]
    },
    {
      templateId: "kiosk-left",
      name: "Kiosk (left)",
      fields: [
        { id: "rows", label: "Rows 1–4", kind: "text" }
      ]
    },
    {
      templateId: "kiosk-right",
      name: "Kiosk (right)",
      fields: [
        { id: "rows", label: "Rows 1–4", kind: "text" }
      ]
    },
    {
      templateId: "store-left",
      name: "Store (left)",
      fields: [
        { id: "aisles", label: "Aisles 1–4", kind: "text" }
      ]
    },
    {
      templateId: "store-right",
      name: "Store (right)",
      fields: [
        { id: "aisles", label: "Aisles 1–4", kind: "text" }
      ]
    },
    {
      templateId: "editor-letter",
      name: "Word from the editor",
      fields: [
        { id: "portrait", label: "Editor portrait", kind: "image" },
        { id: "title", label: "Title", kind: "text" },
        { id: "body", label: "Letter", kind: "text" }
      ]
    },
    {
      templateId: "next-issue-teaser",
      name: "Coming up next",
      fields: [
        { id: "trailer", label: "Trailer video", kind: "video-file" },
        { id: "trailerEmbed", label: "Trailer embed URL", kind: "video-embed" },
        { id: "nextCover", label: "Next issue cover", kind: "image" }
      ]
    },
    {
      templateId: "back-cover-page",
      name: "Back cover",
      fields: [
        { id: "image", label: "Back cover image", kind: "image" },
        { id: "tagline", label: "Tagline", kind: "text" }
      ]
    }
  ]
};
