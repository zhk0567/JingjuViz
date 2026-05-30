import { useEffect, useRef } from 'react';
import * as d3 from 'd3';

type Node = { id: string; weight: number };
type Link = { source: string; target: string; weight: number };

export function NetworkGraph({
  nodes,
  links,
  highlight,
  selectedId,
  onSelectNode,
  width = 640,
  height = 480,
}: {
  nodes: Node[];
  links: Link[];
  highlight?: Set<string>;
  selectedId?: string | null;
  onSelectNode?: (id: string) => void;
  width?: number;
  height?: number;
}) {
  const ref = useRef<SVGSVGElement>(null);
  const simRef = useRef<d3.Simulation<d3.SimulationNodeDatum & Node, undefined> | null>(null);

  useEffect(() => {
    if (!ref.current || !nodes.length) return;
    const svg = d3.select(ref.current);
    svg.selectAll('*').remove();

    const simNodes = nodes.map((n) => ({ ...n }));
    const simLinks = links.map((l) => ({ ...l }));

    const simulation = d3
      .forceSimulation(simNodes as (d3.SimulationNodeDatum & Node)[])
      .force(
        'link',
        d3
          .forceLink(simLinks)
          .id((d) => (d as Node).id)
          .distance(45)
          .strength(0.35),
      )
      .force('charge', d3.forceManyBody().strength(-140))
      .force('center', d3.forceCenter(width / 2, height / 2));

    simRef.current = simulation;

    const link = svg
      .append('g')
      .attr('stroke', '#c9a227')
      .attr('stroke-opacity', 0.35)
      .selectAll('line')
      .data(simLinks)
      .join('line')
      .attr('stroke-width', (d) => Math.max(1, Math.sqrt((d as Link).weight)));

    const node = svg
      .append('g')
      .selectAll('circle')
      .data(simNodes)
      .join('circle')
      .attr('r', (d) => 5 + Math.sqrt((d as Node).weight))
      .attr('fill', '#b83232')
      .attr('stroke', '#c9a227')
      .attr('cursor', 'pointer')
      .on('click', (_, d) => onSelectNode?.((d as Node).id));

    const label = svg
      .append('g')
      .selectAll('text')
      .data(simNodes.filter((n) => (n as Node).weight >= 1))
      .join('text')
      .text((d) => (d as Node).id)
      .attr('font-size', 9)
      .attr('fill', '#f5e6c8')
      .attr('pointer-events', 'none');

    simulation.on('tick', () => {
      link
        .attr('x1', (d) => (d.source as { x: number }).x)
        .attr('y1', (d) => (d.source as { y: number }).y)
        .attr('x2', (d) => (d.target as { x: number }).x)
        .attr('y2', (d) => (d.target as { y: number }).y);
      node.attr('cx', (d) => (d as { x: number }).x).attr('cy', (d) => (d as { y: number }).y);
      label.attr('x', (d) => (d as { x: number }).x + 8).attr('y', (d) => (d as { y: number }).y + 3);
    });

    return () => {
      simulation.stop();
      simRef.current = null;
    };
  }, [nodes, links, width, height, onSelectNode]);

  useEffect(() => {
    if (!ref.current) return;
    d3.select(ref.current)
      .selectAll('circle')
      .attr('fill', (d) => {
        const id = (d as Node).id;
        if (selectedId === id) return '#f5e6c8';
        if (highlight?.has(id)) return '#e8c547';
        return '#b83232';
      })
      .attr('stroke-width', (d) => ((d as Node).id === selectedId ? 2 : 1));
  }, [highlight, selectedId]);

  return <svg ref={ref} width={width} height={height} style={{ background: '#1a1410', width: '100%', maxWidth: width }} />;
}
