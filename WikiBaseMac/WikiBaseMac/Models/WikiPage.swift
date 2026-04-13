import Foundation

struct WikiPage: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let tenantId: String
    let title: String
    let slug: String
    let type: PageType
    let content: String
    let tags: [String]
    let sources: [String]
    let createdAt: Date
    let updatedAt: Date
    let wordCount: Int
    let linkCount: Int
    let backlinks: [String]?
    let metadata: PageMetadata?

    enum CodingKeys: String, CodingKey {
        case id
        case tenantId = "tenant_id"
        case title, slug, type, content, tags, sources
        case createdAt = "created_at"
        case updatedAt = "updated_at"
        case wordCount = "word_count"
        case linkCount = "link_count"
        case backlinks, metadata
    }

    static func == (lhs: WikiPage, rhs: WikiPage) -> Bool {
        lhs.id == rhs.id
    }

    func hash(into hasher: inout Hasher) {
        hasher.combine(id)
    }
}

enum PageType: String, Codable, Hashable, Sendable, CaseIterable {
    case source
    case entity
    case concept
    case analysis
    case synthesis

    var displayName: String {
        switch self {
        case .source: return "Sources"
        case .entity: return "Entities"
        case .concept: return "Concepts"
        case .analysis: return "Analyses"
        case .synthesis: return "Syntheses"
        }
    }

    var singularName: String {
        switch self {
        case .source: return "Source"
        case .entity: return "Entity"
        case .concept: return "Concept"
        case .analysis: return "Analysis"
        case .synthesis: return "Synthesis"
        }
    }

    var iconName: String {
        switch self {
        case .source: return "doc.text"
        case .entity: return "person.2"
        case .concept: return "lightbulb"
        case .analysis: return "chart.bar.doc.horizontal"
        case .synthesis: return "arrow.triangle.merge"
        }
    }

    var color: String {
        switch self {
        case .source: return "blue"
        case .entity: return "green"
        case .concept: return "purple"
        case .analysis: return "orange"
        case .synthesis: return "pink"
        }
    }
}

struct PageMetadata: Codable, Hashable, Sendable {
    let author: String?
    let publicationDate: String?
    let url: String?
    let entityType: String?
    let summary: String?

    enum CodingKeys: String, CodingKey {
        case author
        case publicationDate = "publication_date"
        case url
        case entityType = "entity_type"
        case summary
    }
}

struct PageVersion: Codable, Identifiable, Sendable {
    let id: String
    let pageId: String
    let version: Int
    let content: String
    let createdAt: Date
    let changeDescription: String?

    enum CodingKeys: String, CodingKey {
        case id
        case pageId = "page_id"
        case version, content
        case createdAt = "created_at"
        case changeDescription = "change_description"
    }
}

struct SearchResult: Codable, Identifiable, Sendable {
    var id: String { pageId }
    let pageId: String
    let title: String
    let type: PageType
    let snippet: String
    let score: Double
    let tags: [String]

    enum CodingKeys: String, CodingKey {
        case pageId = "page_id"
        case title, type, snippet, score, tags
    }
}
