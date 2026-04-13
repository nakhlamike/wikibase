import Foundation

enum PageType: String, Codable, Sendable, CaseIterable, Identifiable {
    case source
    case entity
    case concept
    case analysis
    case synthesis

    var id: String { rawValue }

    var displayName: String {
        rawValue.capitalized
    }

    var pluralName: String {
        switch self {
        case .source: "Sources"
        case .entity: "Entities"
        case .concept: "Concepts"
        case .analysis: "Analyses"
        case .synthesis: "Syntheses"
        }
    }

    var iconName: String {
        switch self {
        case .source: "doc.text"
        case .entity: "person.crop.rectangle"
        case .concept: "lightbulb"
        case .analysis: "chart.bar.xaxis"
        case .synthesis: "arrow.triangle.merge"
        }
    }

    var accentColorName: String {
        switch self {
        case .source: "blue"
        case .entity: "purple"
        case .concept: "orange"
        case .analysis: "green"
        case .synthesis: "pink"
        }
    }
}

struct WikiPage: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let tenantId: String?
    let title: String
    let type: PageType
    let content: String?
    let tags: [String]
    let sources: [String]
    let linkedPages: [String]?
    let createdAt: Date?
    let updatedAt: Date?
    let wordCount: Int?

    enum CodingKeys: String, CodingKey {
        case id
        case tenantId = "tenant_id"
        case title, type, content, tags, sources
        case linkedPages = "linked_pages"
        case createdAt = "created_at"
        case updatedAt = "updated_at"
        case wordCount = "word_count"
    }

    var seeAlso: [String] {
        linkedPages ?? []
    }

    var formattedDate: String {
        guard let date = updatedAt ?? createdAt else { return "Unknown" }
        let formatter = RelativeDateTimeFormatter()
        formatter.unitsStyle = .abbreviated
        return formatter.localizedString(for: date, relativeTo: .now)
    }

    var snippet: String {
        guard let content else { return "" }
        let cleaned = content
            .replacingOccurrences(of: #"---[\s\S]*?---"#, with: "", options: .regularExpression)
            .replacingOccurrences(of: #"#+\s"#, with: "", options: .regularExpression)
            .replacingOccurrences(of: #"\[!\w+\]"#, with: "", options: .regularExpression)
            .replacingOccurrences(of: #"\[\[([^\]]+)\]\]"#, with: "$1", options: .regularExpression)
            .trimmingCharacters(in: .whitespacesAndNewlines)
        return String(cleaned.prefix(200))
    }
}
