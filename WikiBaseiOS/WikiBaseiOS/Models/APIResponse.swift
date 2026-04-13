import Foundation

struct Envelope<T: Codable>: Codable {
    let success: Bool
    let data: T?
    let error: APIErrorDetail?
    let message: String?
}

struct APIErrorDetail: Codable, Sendable {
    let code: String?
    let message: String
    let details: String?
}

struct PaginatedResponse<T: Codable>: Codable {
    let items: [T]
    let total: Int
    let page: Int
    let pageSize: Int
    let totalPages: Int

    enum CodingKeys: String, CodingKey {
        case items, total, page
        case pageSize = "page_size"
        case totalPages = "total_pages"
    }
}

struct QueryRequest: Codable, Sendable {
    let query: String
    let tier: String?
    let maxSources: Int?
    let tags: [String]?

    enum CodingKeys: String, CodingKey {
        case query, tier
        case maxSources = "max_sources"
        case tags
    }
}

struct UploadResponse: Codable, Sendable {
    let documentId: String
    let filename: String
    let status: DocumentStatus

    enum CodingKeys: String, CodingKey {
        case documentId = "document_id"
        case filename, status
    }
}

struct SearchRequest: Codable, Sendable {
    let query: String
    let types: [String]?
    let tags: [String]?
    let page: Int?
    let pageSize: Int?

    enum CodingKeys: String, CodingKey {
        case query, types, tags, page
        case pageSize = "page_size"
    }
}

struct HealthResponse: Codable, Sendable {
    let status: String
    let version: String?
    let uptime: Double?
}
