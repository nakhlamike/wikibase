import SwiftUI

struct GraphView: View {
    let apiClient: APIClient
    let tenantId: String

    @State private var viewModel: GraphViewModel
    @State private var draggedNodeId: String?
    @State private var canvasSize: CGSize = .zero

    init(apiClient: APIClient, tenantId: String) {
        self.apiClient = apiClient
        self.tenantId = tenantId
        self._viewModel = State(initialValue: GraphViewModel(apiClient: apiClient, tenantId: tenantId))
    }

    var body: some View {
        VStack(spacing: 0) {
            graphToolbar
            Divider()

            ZStack {
                if viewModel.isLoading {
                    ProgressView("Loading knowledge graph...")
                } else if viewModel.simulationNodes.isEmpty {
                    ContentUnavailableView(
                        "No Graph Data",
                        systemImage: "circle.grid.cross",
                        description: Text("Add pages to your wiki to see the knowledge graph.")
                    )
                } else {
                    graphCanvas
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(Color(nsColor: .textBackgroundColor))
        }
        .task {
            await viewModel.loadGraph()
            viewModel.startSimulation()
        }
        .onDisappear {
            viewModel.stopSimulation()
        }
    }

    // MARK: - Toolbar

    private var graphToolbar: some View {
        HStack(spacing: 12) {
            Text("Knowledge Graph")
                .font(.headline)

            Spacer()

            // Type filter
            Picker("Filter", selection: $viewModel.filterType) {
                Text("All Types").tag(nil as PageType?)
                ForEach(PageType.allCases, id: \.self) { type in
                    Label(type.displayName, systemImage: type.iconName)
                        .tag(type as PageType?)
                }
            }
            .frame(width: 160)

            Divider()
                .frame(height: 20)

            // Zoom controls
            HStack(spacing: 4) {
                Button {
                    withAnimation { viewModel.zoomScale = max(0.25, viewModel.zoomScale - 0.25) }
                } label: {
                    Image(systemName: "minus.magnifyingglass")
                }
                .buttonStyle(.bordered)
                .controlSize(.small)

                Text("\(Int(viewModel.zoomScale * 100))%")
                    .font(.caption.monospaced())
                    .frame(width: 44)

                Button {
                    withAnimation { viewModel.zoomScale = min(3.0, viewModel.zoomScale + 0.25) }
                } label: {
                    Image(systemName: "plus.magnifyingglass")
                }
                .buttonStyle(.bordered)
                .controlSize(.small)

                Button {
                    withAnimation { viewModel.zoomScale = 1.0; viewModel.panOffset = .zero }
                } label: {
                    Image(systemName: "arrow.counterclockwise")
                }
                .buttonStyle(.bordered)
                .controlSize(.small)
            }

            Divider()
                .frame(height: 20)

            // Simulation toggle
            Button {
                if viewModel.isSimulating {
                    viewModel.stopSimulation()
                } else {
                    viewModel.startSimulation()
                }
            } label: {
                Label(
                    viewModel.isSimulating ? "Pause" : "Resume",
                    systemImage: viewModel.isSimulating ? "pause.fill" : "play.fill"
                )
            }
            .buttonStyle(.bordered)
            .controlSize(.small)

            // Legend
            legendView
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 10)
        .background(.bar)
    }

    private var legendView: some View {
        HStack(spacing: 8) {
            ForEach(PageType.allCases, id: \.self) { type in
                HStack(spacing: 4) {
                    Circle()
                        .fill(nodeColor(type))
                        .frame(width: 8, height: 8)
                    Text(type.singularName)
                        .font(.caption2)
                        .foregroundStyle(.secondary)
                }
            }
        }
    }

    // MARK: - Canvas

    private var graphCanvas: some View {
        GeometryReader { geo in
            let size = geo.size

            TimelineView(.animation(minimumInterval: 1.0 / 30.0)) { _ in
                Canvas { context, canvasSize in
                    let transform = CGAffineTransform(translationX: viewModel.panOffset.width, y: viewModel.panOffset.height)
                        .scaledBy(x: viewModel.zoomScale, y: viewModel.zoomScale)

                    // Draw edges
                    for edge in viewModel.filteredEdges {
                        guard let sourceNode = viewModel.simulationNodes.first(where: { $0.id == edge.sourceId }),
                              let targetNode = viewModel.simulationNodes.first(where: { $0.id == edge.targetId }) else {
                            continue
                        }

                        let start = sourceNode.position.applying(transform)
                        let end = targetNode.position.applying(transform)

                        var path = Path()
                        path.move(to: start)
                        path.addLine(to: end)

                        context.stroke(
                            path,
                            with: .color(.primary.opacity(0.08)),
                            lineWidth: max(1, CGFloat(edge.weight) * 2)
                        )
                    }

                    // Draw nodes
                    for node in viewModel.filteredNodes {
                        let pos = node.position.applying(transform)
                        let radius = node.graphNode.radius * viewModel.zoomScale
                        let rect = CGRect(
                            x: pos.x - radius,
                            y: pos.y - radius,
                            width: radius * 2,
                            height: radius * 2
                        )

                        let isSelected = node.id == viewModel.selectedNodeId
                        let isHovered = node.id == viewModel.hoveredNodeId

                        let color = nodeColor(node.graphNode.type)

                        // Glow for selected/hovered
                        if isSelected || isHovered {
                            let glowRect = rect.insetBy(dx: -4, dy: -4)
                            context.fill(
                                Circle().path(in: glowRect),
                                with: .color(color.opacity(0.3))
                            )
                        }

                        // Node circle
                        context.fill(
                            Circle().path(in: rect),
                            with: .color(color.opacity(isSelected ? 1.0 : 0.8))
                        )

                        context.stroke(
                            Circle().path(in: rect),
                            with: .color(color),
                            lineWidth: isSelected ? 3 : 1
                        )

                        // Label
                        if viewModel.zoomScale > 0.6 {
                            let labelText = Text(node.graphNode.label)
                                .font(.caption2)
                                .foregroundColor(.primary)

                            context.draw(
                                context.resolve(labelText),
                                at: CGPoint(x: pos.x, y: pos.y + radius + 10)
                            )
                        }
                    }
                }
                .gesture(
                    DragGesture()
                        .onChanged { value in
                            if draggedNodeId == nil {
                                // Check if dragging a node
                                let adjustedLocation = CGPoint(
                                    x: (value.startLocation.x - viewModel.panOffset.width) / viewModel.zoomScale,
                                    y: (value.startLocation.y - viewModel.panOffset.height) / viewModel.zoomScale
                                )
                                for node in viewModel.simulationNodes {
                                    let dx = node.position.x - adjustedLocation.x
                                    let dy = node.position.y - adjustedLocation.y
                                    if sqrt(dx * dx + dy * dy) < node.graphNode.radius + 10 {
                                        draggedNodeId = node.id
                                        viewModel.pinNode(node.id, at: node.position)
                                        break
                                    }
                                }
                            }

                            if let draggedId = draggedNodeId {
                                let pos = CGPoint(
                                    x: (value.location.x - viewModel.panOffset.width) / viewModel.zoomScale,
                                    y: (value.location.y - viewModel.panOffset.height) / viewModel.zoomScale
                                )
                                viewModel.pinNode(draggedId, at: pos)
                            } else {
                                viewModel.panOffset = CGSize(
                                    width: viewModel.panOffset.width + value.translation.width,
                                    height: viewModel.panOffset.height + value.translation.height
                                )
                            }
                        }
                        .onEnded { _ in
                            if let draggedId = draggedNodeId {
                                viewModel.unpinNode(draggedId)
                                draggedNodeId = nil
                            }
                        }
                )
                .gesture(
                    MagnifyGesture()
                        .onChanged { value in
                            viewModel.zoomScale = max(0.25, min(3.0, value.magnification))
                        }
                )
                .onTapGesture { location in
                    let adjustedLocation = CGPoint(
                        x: (location.x - viewModel.panOffset.width) / viewModel.zoomScale,
                        y: (location.y - viewModel.panOffset.height) / viewModel.zoomScale
                    )
                    for node in viewModel.simulationNodes {
                        let dx = node.position.x - adjustedLocation.x
                        let dy = node.position.y - adjustedLocation.y
                        if sqrt(dx * dx + dy * dy) < node.graphNode.radius + 10 {
                            viewModel.selectedNodeId = node.id
                            NotificationCenter.default.post(
                                name: .navigateToPage,
                                object: node.id
                            )
                            return
                        }
                    }
                    viewModel.selectedNodeId = nil
                }
            }
            .onAppear {
                canvasSize = size
            }
        }
    }

    private func nodeColor(_ type: PageType) -> Color {
        switch type {
        case .source: return .blue
        case .entity: return .green
        case .concept: return .purple
        case .analysis: return .orange
        case .synthesis: return .pink
        }
    }
}
