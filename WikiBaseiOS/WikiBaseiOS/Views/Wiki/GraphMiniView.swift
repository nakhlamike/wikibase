import SwiftUI

struct GraphMiniView: View {
    let pages: [WikiPage]
    @State private var nodes: [GraphNode] = []
    @State private var edges: [GraphEdge] = []
    @State private var selectedNode: GraphNode?
    @State private var scale: CGFloat = 1.0
    @State private var offset: CGSize = .zero

    struct GraphNode: Identifiable {
        let id: String
        let title: String
        let type: PageType
        var position: CGPoint
        let connections: Int
    }

    struct GraphEdge: Identifiable {
        let id: String
        let from: String
        let to: String
    }

    var body: some View {
        GeometryReader { geometry in
            ZStack {
                // Background
                Color(.systemBackground)

                // Edges
                ForEach(edges) { edge in
                    if let fromNode = nodes.first(where: { $0.id == edge.from }),
                       let toNode = nodes.first(where: { $0.id == edge.to }) {
                        Path { path in
                            path.move(to: transform(fromNode.position, in: geometry.size))
                            path.addLine(to: transform(toNode.position, in: geometry.size))
                        }
                        .stroke(Color(.tertiaryLabel), lineWidth: 0.5)
                    }
                }

                // Nodes
                ForEach(nodes) { node in
                    let pos = transform(node.position, in: geometry.size)
                    let nodeSize = max(8, min(20, CGFloat(node.connections) * 3 + 6))

                    Circle()
                        .fill(nodeColor(node.type))
                        .frame(width: nodeSize, height: nodeSize)
                        .overlay(
                            Circle()
                                .stroke(selectedNode?.id == node.id ? Color.white : Color.clear, lineWidth: 2)
                        )
                        .shadow(color: nodeColor(node.type).opacity(0.4), radius: 3)
                        .position(pos)
                        .onTapGesture {
                            withAnimation(.snappy(duration: 0.2)) {
                                selectedNode = selectedNode?.id == node.id ? nil : node
                            }
                            UIImpactFeedbackGenerator(style: .light).impactOccurred()
                        }

                    if selectedNode?.id == node.id || (scale > 1.5 && nodeSize > 12) {
                        Text(node.title)
                            .font(.system(size: 9, weight: .medium))
                            .foregroundStyle(.primary)
                            .lineLimit(1)
                            .padding(.horizontal, 4)
                            .padding(.vertical, 2)
                            .background(.ultraThinMaterial)
                            .clipShape(RoundedRectangle(cornerRadius: 4))
                            .position(x: pos.x, y: pos.y - nodeSize / 2 - 10)
                    }
                }

                // Legend
                VStack(alignment: .leading, spacing: 4) {
                    ForEach(PageType.allCases) { type in
                        let count = nodes.filter { $0.type == type }.count
                        if count > 0 {
                            HStack(spacing: 4) {
                                Circle()
                                    .fill(nodeColor(type))
                                    .frame(width: 6, height: 6)
                                Text("\(type.displayName) (\(count))")
                                    .font(.system(size: 9))
                                    .foregroundStyle(.secondary)
                            }
                        }
                    }
                }
                .padding(8)
                .background(.ultraThinMaterial)
                .clipShape(RoundedRectangle(cornerRadius: 8))
                .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
                .padding(8)

                // Selected node info
                if let node = selectedNode {
                    VStack(alignment: .leading, spacing: 2) {
                        Text(node.title)
                            .font(.caption.weight(.semibold))
                        HStack(spacing: 4) {
                            Image(systemName: node.type.iconName)
                            Text(node.type.displayName)
                        }
                        .font(.caption2)
                        .foregroundStyle(.secondary)
                        Text("\(node.connections) connections")
                            .font(.caption2)
                            .foregroundStyle(.tertiary)
                    }
                    .padding(10)
                    .background(.ultraThinMaterial)
                    .clipShape(RoundedRectangle(cornerRadius: 10))
                    .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .bottomTrailing)
                    .padding(8)
                }
            }
            .gesture(
                MagnifyGesture()
                    .onChanged { value in
                        scale = max(0.5, min(3.0, value.magnification))
                    }
            )
            .simultaneousGesture(
                DragGesture()
                    .onChanged { value in
                        offset = value.translation
                    }
            )
        }
        .clipShape(RoundedRectangle(cornerRadius: 12))
        .onAppear {
            buildGraph()
        }
    }

    // MARK: - Graph Building

    private func buildGraph() {
        let maxNodes = min(pages.count, 80)
        let subset = Array(pages.prefix(maxNodes))

        // Build adjacency from linked pages
        var connectionCount: [String: Int] = [:]
        var edgeSet: Set<String> = []

        for page in subset {
            for linked in page.seeAlso {
                if let target = subset.first(where: { $0.title == linked }) {
                    let edgeId = [page.id, target.id].sorted().joined(separator: "-")
                    if edgeSet.insert(edgeId).inserted {
                        connectionCount[page.id, default: 0] += 1
                        connectionCount[target.id, default: 0] += 1
                        edges.append(GraphEdge(id: edgeId, from: page.id, to: target.id))
                    }
                }
            }
        }

        // Layout using simple force-directed-like positioning
        let angleStep = (2 * Double.pi) / Double(max(1, subset.count))
        let baseRadius: CGFloat = 120

        nodes = subset.enumerated().map { index, page in
            let connections = connectionCount[page.id] ?? 0
            let angle = Double(index) * angleStep
            let radiusJitter = CGFloat.random(in: -30...30)
            let radius = baseRadius + radiusJitter - CGFloat(connections) * 5

            let x = 200 + radius * CGFloat(cos(angle))
            let y = 200 + radius * CGFloat(sin(angle))

            return GraphNode(
                id: page.id,
                title: page.title,
                type: page.type,
                position: CGPoint(x: x, y: y),
                connections: connections
            )
        }
    }

    private func transform(_ point: CGPoint, in size: CGSize) -> CGPoint {
        let centerX = size.width / 2
        let centerY = size.height / 2
        let scaleFactor = min(size.width, size.height) / 400 * scale

        return CGPoint(
            x: centerX + (point.x - 200) * scaleFactor + offset.width,
            y: centerY + (point.y - 200) * scaleFactor + offset.height
        )
    }

    private func nodeColor(_ type: PageType) -> Color {
        switch type {
        case .source: .blue
        case .entity: .purple
        case .concept: .orange
        case .analysis: .green
        case .synthesis: .pink
        }
    }
}
