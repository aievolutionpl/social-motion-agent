# Motion has rhythm

An original silent 8-second vertical composition showing GSAP SplitText word masks, DrawSVG, MorphSVG and transform-based camera focus. Use the local pinned GSAP distribution; the HTML example is a template and is not standalone until copied into a job with its JS files.

    npm ci --ignore-scripts
    python -S studio.py gsap demo --render

The resulting job uses the usual HyperFrames render receipt, probe and variant workflow. The new automated tests also check nonmonotonic seeks and actual plugin output. No automatic publication, client media, or human approval.
