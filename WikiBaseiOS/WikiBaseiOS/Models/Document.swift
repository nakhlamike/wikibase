import Foundation

enum DocumentStatus: String, Codable, Sendable, CaseIterable {
    case pending
    case processing
    case completed
    case failed

    var displayName: String {
        rawValue.capitalized
    }

    var iconName: String {
        switch self {
        case .pending: "clock"
        case .processing: "arrow.triangle.2.circlepath"
        case .completed: "checkmark.circle.fill"
        case .failed: "xmark.circle.fill"
        }
    }

    var tintColor: String {
        switch self {
        case .pending: "secondary"
        case .processing: "blue"
        case .completed: "green"
        case .failed: "red"
        }
    }
}

struct Document: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let tenantId: String?
    let filename: String
    let originalFilename: String?
    let mimeType: String?
    let fileSize: Int?
    let status: DocumentStatus
    let progress: Double?
    let pageCount: Int?
    let errorMessage: String?
    let createdAt: Date?
    let updatedAt: Date?
    let processedAt: Date?
    let tags: [String]?

    enum CodingKeys: String, CodingKey {
        case id
        case tenantId = "tenant_id"
        case filename
        case originalFilename = "original_filename"
        case mimeType = "mime_type"
        case fileSize = "file_size"
        case status, progress
        case pageCount = "page_count"
        case errorMessage = "error_message"
        case createdAt = "created_at"
        case updatedAt = "updated_at"
        case processedAt = "processed_at"
        case tags
    }

    var displayName: String {
        originalFilename ?? filename
    }

    var formattedFileSize: String {
        guard let size = fileSize else { return "Unknown" }
        let formatter = ByteCountFormatter()
        formatter.allowedUnits = [.useKB, .useMB, .useGB]
        formatter.countStyle = .file
        return formatter.string(fromByteCount: Int64(size))
    }

    var fileTypeIcon: String {
        guard let mime = mimeType else { return "doc" }
        if mime.contains("pdf") { return "doc.richtext" }
        if mime.contains("markdown") || mime.contains("text") { return "doc.plaintext" }
        if mime.contains("image") { return "photo" }
        if mime.contains("html") { return "globe" }
        return "doc"
    }
}
