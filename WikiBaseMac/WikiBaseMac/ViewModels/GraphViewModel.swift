import Foundation
import SwiftUI

@Observable
@MainActor
final class GraphViewModel {
    let apiClient: APIClient
    let tenantId: String

    var graphData: GraphData?
    var simulationNodes: [SimulationNode] = []
    var edges: [GraphEdge] = []
    var isLoading = false
    var isSimulating = false
    var error: String?
    var selectedNodeId: String?
    var hoveredNodeId: String?
    var filterType: PageType?
    var zoomScale: CGFloat = 1.0
    var panOffset: CGSize = .zero

    private var simulationTimer: Timer?
    private let damping: CGFloat = 0.85
    private let springStrength: CGFloat = 0.005
    private let repulsionStrength: CGFloat = 5000
    private let centerGravity: CGFloat = 0.01

    init(apiClient: APIClient, tenantId: String) {
        self.apiClient = apiClient
        self.tenantId = tenantId
    }

    func loadGraph() async {
        isLoading = true
        error = nil
        do {
            let data = try await apiClient.getGraph(tenantId: tenantId)
            graphData = data
            edges = data.edges
            initializeSimulation(data: data)
        } catch {
            self.error = error.localizedDescription
        }
        isLoading = false
    }

    private func initializeSimulation(data: GraphData) {
        let canvasSize = CGSize(width: 800, height: 600)
        let center = CGPoint(x: canvasSize.width / 2, y: canvasSize.height / 2)

        simulationNodes = data.nodes.enumerated().map { index, node in
            let angle = CGFloat(index) / CGFloat(data.nodes.count) * 2 * .pi
            let radius = CGFloat.random(in: 100...250)
            let position = CGPoint(
                x: center.x + cos(angle) * radius,
                y: center.y + sin(angle) * radius
            )
            return SimulationNode(graphNode: node, position: position)
        }
    }

    func startSimulation() {
        isSimulating = true
        simulationTimer = Timer.scheduledTimer(withTimeInterval: 1.0 / 60.0, repeats: true) { [weak self] _ in
            Task { @MainActor in
                self?.simulationStep()
            }
        }
    }

    func stopSimulation() {
        isSimulating = false
        simulationTimer?.invalidate()
        simulationTimer = nil
    }

    private func simulationStep() {
        let nodeCount = simulationNodes.count
        guard nodeCount > 0 else { return }

        let canvasCenter = CGPoint(x: 400, y: 300)

        // Repulsion between all pairs
        for i in 0..<nodeCount {
            guard !simulationNodes[i].isPinned else { continue }

            var forceX: CGFloat = 0
            var forceY: CGFloat = 0

            for j in 0..<nodeCount where i != j {
                let dx = simulationNodes[i].position.x - simulationNodes[j].position.x
                let dy = simulationNodes[i].position.y - simulationNodes[j].position.y
                let distSq = max(dx * dx + dy * dy, 1)
                let force = repulsionStrength / distSq
                let dist = sqrt(distSq)
                forceX += (dx / dist) * force
                forceY += (dy / dist) * force
            }

            // Spring forces for connected edges
            for edge in edges {
                let connectedId: String?
                if edge.sourceId == simulationNodes[i].id {
                    connectedId = edge.targetId
                } else if edge.targetId == simulationNodes[i].id {
                    connectedId = edge.sourceId
                } else {
                    connectedId = nil
                }

                if let connectedId, let other = simulationNodes.first(where: { $0.id == connectedId }) {
                    let dx = other.position.x - simulationNodes[i].position.x
                    let dy = other.position.y - simulationNodes[i].position.y
                    let dist = sqrt(dx * dx + dy * dy)
                    let idealLength: CGFloat = 120
                    let displacement = dist - idealLength
                    forceX += (dx / max(dist, 1)) * displacement * springStrength
                    forceY += (dy / max(dist, 1)) * displacement * springStrength
                }
            }

            // Center gravity
            let cx = canvasCenter.x - simulationNodes[i].position.x
            let cy = canvasCenter.y - simulationNodes[i].position.y
            forceX += cx * centerGravity
            forceY += cy * centerGravity

            // Update velocity and position
            simulationNodes[i].velocity.x = (simulationNodes[i].velocity.x + forceX) * damping
            simulationNodes[i].velocity.y = (simulationNodes[i].velocity.y + forceY) * damping
            simulationNodes[i].position.x += simulationNodes[i].velocity.x
            simulationNodes[i].position.y += simulationNodes[i].velocity.y
        }
    }

    func pinNode(_ id: String, at position: CGPoint) {
        if let node = simulationNodes.first(where: { $0.id == id }) {
            node.isPinned = true
            node.position = position
        }
    }

    func unpinNode(_ id: String) {
        if let node = simulationNodes.first(where: { $0.id == id }) {
            node.isPinned = false
        }
    }

    var filteredNodes: [SimulationNode] {
        guard let filterType else { return simulationNodes }
        return simulationNodes.filter { $0.graphNode.type == filterType }
    }

    var filteredEdges: [GraphEdge] {
        guard let filterType else { return edges }
        let visibleIds = Set(filteredNodes.map(\.id))
        return edges.filter { visibleIds.contains($0.sourceId) && visibleIds.contains($0.targetId) }
    }
}
