import Foundation

struct QueryResult: Codable, Identifiable, Sendable {
    let id: String
    let tenantId: String
    let query: String
    let answer: String
    let sources: [QuerySource]
    let tier: QueryTier
    let cost: QueryCost
    let createdAt: Date
    let filedAs: String?
    let metadata: QueryMetadata?

    enum CodingKeys: String, CodingKey {
        case id
        case tenantId = "tenant_id"
        case query, answer, sources, tier, cost
        case createdAt = "created_at"
        case filedAs = "filed_as"
        case metadata
    }
}

struct QuerySource: Codable, Identifiable, Hashable, Sendable {
    var id: String { pageId }
    let pageId: String
    let title: String
    let type: PageType
    let relevance: Double
    let excerpt: String

    enum CodingKeys: String, CodingKey {
        case pageId = "page_id"
        case title, type, relevance, excerpt
    }
}

enum QueryTier: String, Codable, Sendable {
    case quick
    case standard
    case deep

    var displayName: String {
        switch self {
        case .quick: return "Quick"
        case .standard: return "Standard"
        case .deep: return "Deep"
        }
    }

    var iconName: String {
        switch self {
        case .quick: return "hare"
        case .standard: return "magnifyingglass"
        case .deep: return "brain.head.profile"
        }
    }
}

struct QueryCost: Codable, Sendable {
    let inputTokens: Int
    let outputTokens: Int
    let totalTokens: Int
    let estimatedCostUSD: Double

    enum CodingKeys: String, CodingKey {
        case inputTokens = "input_tokens"
        case outputTokens = "output_tokens"
        case totalTokens = "total_tokens"
        case estimatedCostUSD = "estimated_cost_usd"
    }
}

struct QueryMetadata: Codable, Sendable {
    let modelUsed: String?
    let processingTimeMs: Int?
    let pagesConsulted: Int?
    let confidenceScore: Double?

    enum CodingKeys: String, CodingKey {
        case modelUsed = "model_used"
        case processingTimeMs = "processing_time_ms"
        case pagesConsulted = "pages_consulted"
        case confidenceScore = "confidence_score"
    }
}

// MARK: - Chat Message

struct ChatMessage: Identifiable, Sendable {
    let id: String
    let role: ChatRole
    let content: String
    let timestamp: Date
    let queryResult: QueryResult?
    let isStreaming: Bool

    init(
        id: String = UUID().uuidString,
        role: ChatRole,
        content: String,
        timestamp: Date = Date(),
        queryResult: QueryResult? = nil,
        isStreaming: Bool = false
    ) {
        self.id = id
        self.role = role
        self.content = content
        self.timestamp = timestamp
        self.queryResult = queryResult
        self.isStreaming = isStreaming
    }
}

enum ChatRole: String, Sendable {
    case user
    case assistant
    case system
}
