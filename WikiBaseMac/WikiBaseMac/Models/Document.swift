import Foundation

struct Document: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let tenantId: String
    let filename: String
    let originalFilename: String
    let mimeType: String
    let size: Int
    let status: DocumentStatus
    let createdAt: Date
    let updatedAt: Date
    let metadata: DocumentMetadata?
    let error: String?

    enum CodingKeys: String, CodingKey {
        case id
        case tenantId = "tenant_id"
        case filename
        case originalFilename = "original_filename"
        case mimeType = "mime_type"
        case size, status
        case createdAt = "created_at"
        case updatedAt = "updated_at"
        case metadata, error
    }

    var formattedSize: String {
        ByteCountFormatter.string(fromByteCount: Int64(size), countStyle: .file)
    }
}

enum DocumentStatus: String, Codable, Hashable, Sendable, CaseIterable {
    case pending
    case uploading
    case processing
    case ingesting
    case completed
    case failed
    case archived

    var displayName: String {
        switch self {
        case .pending: return "Pending"
        case .uploading: return "Uploading"
        case .processing: return "Processing"
        case .ingesting: return "Ingesting"
        case .completed: return "Completed"
        case .failed: return "Failed"
        case .archived: return "Archived"
        }
    }

    var iconName: String {
        switch self {
        case .pending: return "clock"
        case .uploading: return "arrow.up.circle"
        case .processing: return "gearshape.2"
        case .ingesting: return "arrow.triangle.2.circlepath"
        case .completed: return "checkmark.circle.fill"
        case .failed: return "exclamationmark.triangle.fill"
        case .archived: return "archivebox"
        }
    }

    var color: String {
        switch self {
        case .pending: return "secondary"
        case .uploading: return "blue"
        case .processing: return "orange"
        case .ingesting: return "purple"
        case .completed: return "green"
        case .failed: return "red"
        case .archived: return "gray"
        }
    }
}

struct DocumentMetadata: Codable, Hashable, Sendable {
    let author: String?
    let title: String?
    let pageCount: Int?
    let wordCount: Int?
    let language: String?
    let extractedAt: Date?

    enum CodingKeys: String, CodingKey {
        case author, title
        case pageCount = "page_count"
        case wordCount = "word_count"
        case language
        case extractedAt = "extracted_at"
    }
}

struct UploadProgress: Sendable {
    let documentId: String
    let filename: String
    let bytesUploaded: Int64
    let totalBytes: Int64
    let status: DocumentStatus

    var fractionCompleted: Double {
        guard totalBytes > 0 else { return 0 }
        return Double(bytesUploaded) / Double(totalBytes)
    }
}
