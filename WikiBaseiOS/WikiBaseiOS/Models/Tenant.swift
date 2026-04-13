import Foundation

struct Tenant: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let name: String
    let slug: String
    let createdAt: Date?
    let updatedAt: Date?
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

    enum CodingKeys: String, CodingKey {
        case maxDocuments = "max_documents"
        case maxPagesPerDocument = "max_pages_per_document"
        case enabledFeatures = "enabled_features"
    }
}
