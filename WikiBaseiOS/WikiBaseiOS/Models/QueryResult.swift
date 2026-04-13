import Foundation

struct QueryResult: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let query: String
    let answer: String
    let tier: QueryTier
    let sources: [QuerySource]
    let confidence: Double?
    let processingTimeMs: Int?
    let createdAt: Date?

    enum CodingKeys: String, CodingKey {
        case id, query, answer, tier, sources, confidence
        case processingTimeMs = "processing_time_ms"
        case createdAt = "created_at"
    }
}

enum QueryTier: String, Codable, Sendable {
    case fast
    case standard
    case deep

    var displayName: String {
        rawValue.capitalized
    }

    var iconName: String {
        switch self {
        case .fast: "hare"
        case .standard: "gauge.medium"
        case .deep: "brain"
        }
    }

    var description: String {
        switch self {
        case .fast: "Quick lookup from cached knowledge"
        case .standard: "Searches wiki pages for relevant info"
        case .deep: "Deep analysis across all sources"
        }
    }
}

struct QuerySource: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let pageId: String?
    let pageTitle: String
    let pageType: PageType?
    let relevanceScore: Double?
    let excerpt: String?

    enum CodingKeys: String, CodingKey {
        case id
        case pageId = "page_id"
        case pageTitle = "page_title"
        case pageType = "page_type"
        case relevanceScore = "relevance_score"
        case excerpt
    }
}

struct ChatMessage: Identifiable, Hashable {
    let id: UUID
    let role: MessageRole
    let content: String
    let timestamp: Date
    let queryResult: QueryResult?
    let isStreaming: Bool

    init(
        id: UUID = UUID(),
        role: MessageRole,
        content: String,
        timestamp: Date = .now,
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

    static func == (lhs: ChatMessage, rhs: ChatMessage) -> Bool {
        lhs.id == rhs.id
    }

    func hash(into hasher: inout Hasher) {
        hasher.combine(id)
    }
}

enum MessageRole: String, Sendable {
    case user
    case assistant
    case system
}
