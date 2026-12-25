// Material for MkDocs calls mermaid.initialize() again with its own options.
// Add the site defaults to every call, so that they are not lost.
const mermaidInitialize = mermaid.initialize;
mermaid.initialize = (options = {}) =>
    mermaidInitialize({
        ...options,
        flowchart: { curve: "step", ...options.flowchart }
    });

mermaid.initialize({
    startOnLoad: true,
    securityLevel: "loose",
    flowchart: {
        htmlLabels: true
    }
});
