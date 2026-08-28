import Link from "next/link";

const groups = [
  {
    title: "Equations 1–10",
    subtitle: "Spatiotemporal discrete attributes",
    body: "The model builds the 160 × 350 mask, terrain and boundary fields, Gaussian human pressure, 86-waterhole attraction, seasonal forage and fire, then ten species-density layers.",
    source: "services/optimizer/paper_model/model.py · build_fields",
  },
  {
    title: "Equations 11–22",
    subtitle: "Risk and AHP",
    body: "Poaching, conflict, wildfire and resource-scarcity risks are combined using the paper's exact reciprocal pairwise matrix. The API reports λmax, CI and CR as well as the normalized eigenvector.",
    source: "services/optimizer/paper_model/model.py · ahp_report",
  },
  {
    title: "Equations 23–27",
    subtitle: "Resources and optimisation",
    body: "Personnel, UAVs and cameras generate Gaussian influence fields. Integer quantity and budget constraints, sparse high-risk candidates, a 3σ cutoff, and fixed-round differential evolution reproduce the stated solver procedure.",
    source: "paper_model/model.py + differential_evolution.py",
  },
];

export default function Methodology() {
  return <main className="method-page">
    <Link className="back" href="/">← Return to planner</Link>
    <p className="eyebrow">METHOD & TRACEABILITY</p>
    <h1>From paper <em>to executable model</em></h1>
    <p className="method-intro">Every visible result comes from the Python reconstruction. Fixed paper values remain fixed; undisclosed values are versioned assumptions.</p>
    <section className="method-grid">{groups.map((group) => <article className="panel" key={group.title}><span>{group.title}</span><h2>{group.subtitle}</h2><p>{group.body}</p><code>{group.source}</code></article>)}</section>
    <section className="panel finding"><p className="eyebrow">FAITHFULNESS DIAGNOSTIC</p><h2>The published optimisation is not identifiable</h2><p>Equation (25) calculates resource influence, but Equation (27) minimises the unmodified risk from Equations (11)–(17). No displayed equation connects the two. Therefore every feasible deployment has the same objective value in strict mode.</p><p>The application preserves and exposes this limitation. Adding a risk-reduction link would be a new model extension, not a reproduction.</p></section>
    <section className="method-grid boundary-grid">
      <article className="panel"><p className="eyebrow">REPRODUCTION ASSUMPTIONS</p><h2>What had to be supplied</h2><p>The publication omits raw rasters, exact coordinates, Gaussian coefficients, resource prices, hotspot percentage and solver hyperparameters. Synthetic deterministic values are versioned in <code>config/paper-reproduction.json</code>. Budget units are abstract.</p></article>
      <article className="panel"><p className="eyebrow">REPORTED, NOT REPLAYED</p><h2>Transfer and sensitivity</h2><p>The paper reports Etosha, Yellowstone and Kakadu risk values, an investment inflection and sensitivity conclusions. Without its park-specific data and experiment scripts, those claims cannot be independently regenerated and are not hard-coded here.</p></article>
      <article className="panel"><p className="eyebrow">SAFE PRODUCT BOUNDARY</p><h2>Synthetic grid only</h2><p>No point represents a real animal, incident, patrol or access route. This is an inspectable research sandbox, not operational guidance.</p></article>
    </section>
  </main>;
}
