"use client";
import React, { useEffect, useRef, useState } from "react";
import mermaid from "mermaid";

mermaid.initialize({
    startOnLoad: false,
    theme: "default",
    securityLevel: "loose",
});

interface MermaidProps {
    chart: string;
}

export default function Mermaid({ chart }: MermaidProps) {
    const ref = useRef<HTMLDivElement>(null);
    const [svg, setSvg] = useState<string>("");

    useEffect(() => {
        if (ref.current && chart) {
            const id = `mermaid-${Math.random().toString(36).substr(2, 9)}`;
            mermaid.render(id, chart).then(({ svg }) => {
                setSvg(svg);
            }).catch((error) => {
                console.error("Mermaid parsing error:", error);
                setSvg("<p>流程圖渲染失敗</p>"); // Render failed
            });
        }
    }, [chart]);

    return (
        <div
            className="mermaid-container w-full overflow-x-auto p-4 bg-white rounded-lg shadow-sm border border-slate-200"
            ref={ref}
            dangerouslySetInnerHTML={{ __html: svg }}
        />
    );
}
