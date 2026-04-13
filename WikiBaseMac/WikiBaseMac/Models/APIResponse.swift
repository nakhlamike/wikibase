import Foundation

// MARK: - Generic API Envelope

struct APIEnvelope<T: Codable>: Codable {
    let success: Bool
    let data: T?
    let error: APIErrorDetail?
    let meta: APIMeta?
}

struct APIMeta: Codable, Sendable {
    let requestId: String?
    let processingTimeMs: Int?
    let version: String?

    enum CodingKeys: String, CodingKey {
        case requestId = "request_id"
        case processingTimeMs = "processing_time_ms"
        case version
    }
}

// MARK: - Paginated Response

struct PaginatedResponse<T: Codable & Sendable>: Codable, Sendable {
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

// MARK: - Error Types

struct APIErrorDetail: Codable, Sendable {
    let code: String
    let message: String
    let details: [String: String]?
}

enum APIError: LocalizedError, Sendable {
    case invalidURL
    case unauthorized
    case forbidden
    case notFound
    case rateLimited(retryAfter: Int?)
    case serverError(statusCode: Int, message: String)
    case decodingError(String)
    case networkError(String)
    case noData
    case unknown(String)

    var errorDescription: String? {
        switch self {
        case .invalidURL:
            return "Invalid URL configuration"
        case .unauthorized:
            return "Invalid or expired API key"
        case .forbidden:
            return "Access denied for this resource"
        case .notFound:
            return "Resource not found"
        case .rateLimited(let retryAfter):
            if let seconds = retryAfter {
                return "Rate limited. Try again in \(seconds) seconds."
            }
            return "Rate limited. Please try again later."
        case .serverError(let code, let message):
            return "Server error (\(code)): \(message)"
        case .decodingError(let detail):
            return "Failed to parse response: \(detail)"
        case .networkError(let detail):
            return "Network error: \(detail)"
        case .noData:
            return "No data received from server"
        case .unknown(let detail):
            return "Unknown error: \(detail)"
        }
    }
}

// MARK: - Request Types

struct QueryRequest: Codable, Sendable {
    let query: String
    let tier: String?
    let context: [String]?
    let maxSources: Int?

    enum CodingKeys: String, CodingKey {
        case query, tier, context
        case maxSources = "max_sources"
    }
}

struct IngestRequest: Codable, Sendable {
    let documentId: String
    let options: IngestOptions?

    enum CodingKeys: String, CodingKey {
        case documentId = "document_id"
        case options
    }
}

struct IngestOptions: Codable, Sendable {
    let extractImages: Bool?
    let splitChapters: Bool?
    let language: String?

    enum CodingKeys: String, CodingKey {
        case extractImages = "extract_images"
        case splitChapters = "split_chapters"
        case language
    }
}

// MARK: - Job

struct Job: Codable, Identifiable, Sendable {
    let id: String
    let tenantId: String
    let type: JobType
    let status: JobStatus
    let progress: Double
    let message: String?
    let createdAt: Date
    let updatedAt: Date
    let result: JobResult?

    enum CodingKeys: String, CodingKey {
        case id
        case tenantId = "tenant_id"
        case type, status, progress, message
        case createdAt = "created_at"
        case updatedAt = "updated_at"
        case result
    }
}

enum JobType: String, Codable, Sendable {
    case ingest
    case lint
    case export
    case reindex
}

enum JobStatus: String, Codable, Sendable {
    case queued
    case running
    case completed
    case failed
    case cancelled
}

struct JobResult: Codable, Sendable {
    let pagesCreated: Int?
    let pagesUpdated: Int?
    let errors: [String]?
    let warnings: [String]?

    enum CodingKeys: String, CodingKey {
        case pagesCreated = "pages_created"
        case pagesUpdated = "pages_updated"
        case errors, warnings
    }
}

// MARK: - Lint

struct LintReport: Codable, Sendable {
    let timestamp: Date
    let issues: [LintIssue]
    let summary: LintSummary
}

struct LintIssue: Codable, Identifiable, Sendable {
    var id: String { "\(category)-\(pageId ?? "global")-\(message.prefix(20))" }
    let category: LintCategory
    let severity: LintSeverity
    let pageId: String?
    let pageTitle: String?
    let message: String
    let suggestion: String?
    let autoFixable: Bool

    enum CodingKeys: String, CodingKey {
        case category, severity
        case pageId = "page_id"
        case pageTitle = "page_title"
        case message, suggestion
        case autoFixable = "auto_fixable"
    }
}

enum LintCategory: String, Codable, Sendable, CaseIterable {
    case contradiction
    case staleContent = "stale_content"
    case orphanPage = "orphan_page"
    case missingPage = "missing_page"
    case weakCrossRef = "weak_cross_ref"
    case dataGap = "data_gap"
    case formatting

    var displayName: String {
        switch self {
        case .contradiction: return "Contradictions"
        case .staleContent: return "Stale Content"
        case .orphanPage: return "Orphan Pages"
        case .missingPage: return "Missing Pages"
        case .weakCrossRef: return "Weak Cross-References"
        case .dataGap: return "Data Gaps"
        case .formatting: return "Formatting Issues"
        }
    }

    var iconName: String {
        switch self {
        case .contradiction: return "exclamationmark.triangle"
        case .staleContent: return "clock.badge.exclamationmark"
        case .orphanPage: return "link.badge.plus"
        case .missingPage: return "doc.badge.plus"
        case .weakCrossRef: return "arrow.triangle.branch"
        case .dataGap: return "chart.bar.xaxis"
        case .formatting: return "textformat"
        }
    }
}

enum LintSeverity: String, Codable, Sendable {
    case error
    case warning
    case info

    var iconName: String {
        switch self {
        case .error: return "xmark.circle.fill"
        case .warning: return "exclamationmark.triangle.fill"
        case .info: return "info.circle.fill"
        }
    }
}

struct LintSummary: Codable, Sendable {
    let totalIssues: Int
    let errors: Int
    let warnings: Int
    let infos: Int
    let autoFixable: Int

    enum CodingKeys: String, CodingKey {
        case totalIssues = "total_issues"
        case errors, warnings, infos
        case autoFixable = "auto_fixable"
    }
}

// MARK: - Cost

struct CostSummary: Codable, Sendable {
    let totalCostUSD: Double
    let periodStart: Date
    let periodEnd: Date
    let breakdown: [CostBreakdown]

    enum CodingKeys: String, CodingKey {
        case totalCostUSD = "total_cost_usd"
        case periodStart = "period_start"
        case periodEnd = "period_end"
        case breakdown
    }
}

struct CostBreakdown: Codable, Identifiable, Sendable {
    var id: String { category }
    let category: String
    let cost: Double
    let count: Int
}
