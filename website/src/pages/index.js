import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import CodeBlock from '@theme/CodeBlock';

import styles from './index.module.css';

const SECTIONS = [
  ['Getting started', '/docs/getting-started/installation', 'Install the library and load your first race.'],
  ['Examples', '/docs/examples', 'Step-by-step charts: lap times, distributions, positions and team pace.'],
  ['API reference', '/docs/api', 'Functions, objects, columns and the download script.'],
  ['Release notes', '/docs/release-notes', 'What each version contains and its known issues.'],
];

const SNIPPET = `import formulae_api as fe

race = fe.get_session(12, "Sao Paulo", "R")
race.results
race.laps.pick_driver("DEN").pick_clean()`;

export default function Home() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout description={siteConfig.tagline}>
      <header className="hero hero--primary">
        <div className="container">
          <h1 className="hero__title">{siteConfig.title}</h1>
          <p className="hero__subtitle">{siteConfig.tagline}</p>
          <Link className="button button--secondary button--lg" to="/docs/getting-started/installation">
            Get started
          </Link>
        </div>
      </header>
      <main className="container margin-vert--lg">
        <div className={styles.snippet}>
          <CodeBlock language="python">{SNIPPET}</CodeBlock>
        </div>
        <div className="row">
          {SECTIONS.map(([title, to, text]) => (
            <div className="col col--6 margin-bottom--lg" key={to}>
              <Link className={`card padding--lg ${styles.card}`} to={to}>
                <h2>{title}</h2>
                <p>{text}</p>
              </Link>
            </div>
          ))}
        </div>
      </main>
    </Layout>
  );
}
