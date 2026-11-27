// @ts-check
import fs from 'node:fs';
import {createRequire} from 'node:module';
import {themes as prismThemes} from 'prism-react-renderer';

const require = createRequire(import.meta.url);

// Released versions, newest first. Managed with `npm run versions`.
const released = fs.existsSync('./versions.json')
  ? JSON.parse(fs.readFileSync('./versions.json', 'utf8'))
  : [];
// Name of the version being written in docs/ while nothing is released.
const FIRST_VERSION = '0.1.0';
// Address of the published site. The GitHub workflow provides both values;
// on your computer the defaults are used.
const SITE_URL = process.env.SITE_URL || 'http://localhost:3000';
const BASE_URL = `${(process.env.BASE_URL || '').replace(/\/+$/, '')}/`;

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'formulae-api',
  tagline: 'Load and analyse Formula E timing data with pandas',
  favicon: 'img/logo.svg',

  future: {v4: true},

  url: SITE_URL,
  baseUrl: BASE_URL,
  trailingSlash: false,

  onBrokenLinks: 'throw',
  onBrokenAnchors: 'throw',

  // .md files are plain Markdown, .mdx files can use React components.
  markdown: {format: 'detect', hooks: {onBrokenMarkdownLinks: 'throw'}},

  i18n: {defaultLocale: 'en', locales: ['en']},

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          sidebarPath: './sidebars.js',
          versions: {
            current: {
              label: released.length ? 'Next (unreleased)' : `${FIRST_VERSION} (in development)`,
            },
          },
        },
        blog: false,
        theme: {
          customCss: [
            '@fontsource-variable/sora',
            '@fontsource-variable/jetbrains-mono',
            './src/css/custom.css',
          ].map((file) => (file.startsWith('.') ? file : require.resolve(file))),
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      colorMode: {respectPrefersColorScheme: true},
      navbar: {
        title: 'formulae-api',
        logo: {alt: 'formulae-api logo', src: 'img/logo.svg'},
        items: [
          {type: 'docSidebar', sidebarId: 'gettingStarted', label: 'Getting started', position: 'left'},
          {type: 'docSidebar', sidebarId: 'examples', label: 'Examples', position: 'left'},
          {type: 'docSidebar', sidebarId: 'api', label: 'API reference', position: 'left'},
          {type: 'doc', docId: 'release-notes', label: 'Release notes', position: 'left'},
          {type: 'docsVersionDropdown', position: 'right', dropdownActiveClassDisabled: true},
          {
            to: '/docs/getting-started/installation',
            label: 'Get started',
            position: 'right',
            className: 'navbar-cta',
            // Never shown as the active item.
            activeBaseRegex: '^$',
          },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Documentation',
            items: [
              {label: 'Getting started', to: '/docs/getting-started/installation'},
              {label: 'Examples', to: '/docs/examples'},
              {label: 'API reference', to: '/docs/api'},
              {label: 'Release notes', to: '/docs/release-notes'},
            ],
          },
          {
            title: 'Data',
            items: [
              {label: 'FIA Formula E results', href: 'https://results.formulae.fia.com/results'},
            ],
          },
        ],
        copyright: 'formulae-api is an independent project, not affiliated with the FIA or Formula E.',
      },
      prism: {theme: prismThemes.github, darkTheme: prismThemes.dracula},
    }),
};

export default config;
