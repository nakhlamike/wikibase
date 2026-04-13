import Foundation
import SwiftUI

struct GraphNode: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let label: String
    let type: PageType
    let linkCount: Int
    let tags: [String]

    enum CodingKeys: String, CodingKey {
        case id, label, type
        case linkCount = "link_count"
        case tags
    }

    var radius: CGFloat {
        let base: CGFloat = 8
        let scale = CGFloat(min(linkCount, 20)) * 1.5
        return base + scale
    }

    var nodeColor: Color {
        switch type {
        case .source: return .blue
        case .entity: return .green
        case .concept: return .purple
        case .analysis: return .orange
        case .synthesis: return .pink
        }
    }
}

struct GraphEdge: Codable, Identifiable, Hashable, Sendable {
    var id: String { "\(sourceId)-\(targetId)" }
    let sourceId: String
    let targetId: String
    let weight: Double

    enum CodingKeys: String, CodingKey {
        case sourceId = "source_id"
        case targetId = "target_id"
        case weight
    }
}

struct GraphData: Codable, Sendable {
    let nodes: [GraphNode]
    let edges: [GraphEdge]
}

// MARK: - Simulation Node (mutable, for force layout)

@MainActor
final class SimulationNode: Identifiable, ObservableObject {
    let id: String
    let graphNode: GraphNode
    @Published var position: CGPoint
    var velocity: CGPoint = .zero
    var isPinned: Bool = false

    init(graphNode: GraphNode, position: CGPoint) {
        self.id = graphNode.id
        self.graphNode = graphNode
        self.position = position
    }
}
