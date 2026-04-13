import Foundation

struct Tenant: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let name: String
    let slug: String
    let createdAt: Date
    let updatedAt: Date
    let settings: TenantSettings?

    enum CodingKeys: String, CodingKey {
        case id, name, slug
        case createdAt = "created_at"
        case updatedAt = "updated_at"
        case settings
    }
}

struct TenantSettings: Codable, Hashable, Sendable {
    let maxDocuments: Int?
    let maxPagesPerDocument: Int?
    let enabledFeatures: [String]?
    let modelPreference: String?

    enum CodingKeys: String, CodingKey {
        case maxDocuments = "max_documents"
        case maxPagesPerDocument = "max_pages_per_document"
        case enabledFeatures = "enabled_features"
        case modelPreference = "model_preference"
    }
}

struct TenantStats: Codable, Sendable {
    let totalDocuments: Int
    let totalPages: Int
    let totalWords: Int
    let totalLinks: Int
    let totalQueries: Int
    let totalCost: Double
    let pagesByType: [String: Int]
    let recentActivity: [ActivityEntry]

    enum CodingKeys: String, CodingKey {
        case totalDocuments = "total_documents"
        case totalPages = "total_pages"
        case totalWords = "total_words"
        case totalLinks = "total_links"
        case totalQueries = "total_queries"
        case totalCost = "total_cost"
        case pagesByType = "pages_by_type"
        case recentActivity = "recent_activity"
    }
}

struct ActivityEntry: Codable, Identifiable, Sendable {
    var id: String { "\(timestamp)-\(action)" }
    let timestamp: Date
    let action: String
    let details: String

    enum CodingKeys: String, CodingKey {
        case timestamp, action, details
    }
}
