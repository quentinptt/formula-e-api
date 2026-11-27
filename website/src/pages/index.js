import {useState} from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import CodeBlock from '@theme/CodeBlock';

import positions from '@site/docs/examples/img/position-changes-1.png';
import distribution from '@site/docs/examples/img/lap-time-distribution-1.png';
import pace from '@site/docs/examples/img/team-pace-ranking-1.png';
import laps from '@site/docs/examples/img/team-lap-comparison-1.png';
import styles from './index.module.css';

const SNIPPET = `import formulae_api as fe

race = fe.get_session(12, "Sao Paulo", "R")

race.results                      # official classification
race.laps.pick_driver("DEN")      # one row per lap
race.driver_style("DEN")          # team colour and line style`;

const CHARTS = [
  {label: 'Position changes', image: positions, to: '/docs/examples/position-changes'},
  {label: 'Lap distribution', image: distribution, to: '/docs/examples/lap-time-distribution'},
  {label: 'Team pace', image: pace, to: '/docs/examples/team-pace-ranking'},
  {label: 'Lap by lap', image: laps, to: '/docs/examples/team-lap-comparison'},
];

const FEATURES = [
  {
    tag: 'Sessions',
    title: 'Practice, qualifying and race',
    text: 'Laps, results and weather arrive as pandas tables with clean names and types.',
    to: '/docs/api/session',
    wide: true,
  },
  {
    tag: 'Filters',
    title: 'Keep the laps that matter',
    text: 'Chain filters by driver, team, segment, clean laps and quick laps.',
    to: '/docs/api/laps',
  },
  {
    tag: 'Styles',
    title: 'Team colours for each season',
    text: 'One call gives the colour and line style of a driver.',
    to: '/docs/api/session',
  },
  {
    tag: 'Download',
    title: 'Fetch a round or a season',
    text: 'A script downloads the timing files from the FIA results site.',
    to: '/docs/api/download-script',
    wide: true,
  },
];

function Heading({eyebrow, title, children}) {
  return (
    <div className={styles.heading}>
      <p className={styles.eyebrow}>{eyebrow}</p>
      <h2>{title}</h2>
      {children && <p className={styles.lead}>{children}</p>}
    </div>
  );
}

function Hero() {
  return (
    <header className={styles.hero}>
      <div className={styles.heroInner}>
        <div className={styles.heroText}>
          <p className={styles.eyebrow}>Python library</p>
          <h1>
            Formula E data
            <br />
            made for <span>analysis</span>
          </h1>
          <p className={styles.lead}>
            formulae-api turns Formula E timing files into pandas tables, ready for
            filtering and plotting.
          </p>
          <div className={styles.actions}>
            <Link className={styles.primary} to="/docs/getting-started/installation">
              Get started
            </Link>
            <Link className={styles.secondary} to="/docs/api">
              API reference
            </Link>
          </div>
        </div>
        <div className={styles.window}>
          <div className={styles.windowBar} aria-hidden="true">
            <i />
            <i />
            <i />
            <span>race.py</span>
          </div>
          <CodeBlock language="python">{SNIPPET}</CodeBlock>
        </div>
      </div>
    </header>
  );
}

function Gallery() {
  const [selected, setSelected] = useState(0);
  const chart = CHARTS[selected];
  return (
    <section className={styles.section}>
      <Heading eyebrow="Examples" title="See what you can draw">
        Each chart comes with a step-by-step notebook.
      </Heading>
      <div className={styles.tabs} role="group" aria-label="Example charts">
        {CHARTS.map(({label}, index) => (
          <button
            type="button"
            key={label}
            aria-pressed={index === selected}
            onClick={() => setSelected(index)}>
            {label}
          </button>
        ))}
      </div>
      <figure className={styles.figure}>
        <img src={chart.image} alt={`${chart.label} chart made with formulae-api`} />
        <figcaption>
          <Link to={chart.to}>How to draw this chart →</Link>
        </figcaption>
      </figure>
    </section>
  );
}

function Features() {
  return (
    <section className={styles.section}>
      <Heading eyebrow="Features" title="From timing files to answers" />
      <div className={styles.grid}>
        {FEATURES.map(({tag, title, text, to, wide}) => (
          <Link key={title} to={to} className={wide ? `${styles.card} ${styles.wide}` : styles.card}>
            <p className={styles.eyebrow}>{tag}</p>
            <h3>{title}</h3>
            <p>{text}</p>
          </Link>
        ))}
      </div>
    </section>
  );
}

function Start() {
  return (
    <section className={`${styles.section} ${styles.start}`}>
      <Heading eyebrow="Quick start" title="Install, download a season and begin" />
      <div className={styles.command}>
        <CodeBlock language="bash">{`uv venv
uv pip install -e ".[dev]"
python3 scripts/download.py 12`}</CodeBlock>
      </div>
      <div className={styles.actions}>
        <Link className={styles.primary} to="/docs/getting-started/quick-start">
          Follow the quick start
        </Link>
        <Link className={styles.secondary} to="/docs/release-notes">
          Release notes
        </Link>
      </div>
    </section>
  );
}

export default function Home() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout title="Formula E data for Python" description={siteConfig.tagline}>
      <Hero />
      <main>
        <Gallery />
        <Features />
        <Start />
      </main>
    </Layout>
  );
}
