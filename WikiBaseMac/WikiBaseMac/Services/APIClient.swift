import Foundation

actor APIClient {
    let baseURL: String
    let apiKey: String
    private let session: URLSession
    private let decoder: JSONDecoder

    init(baseURL: String, apiKey: String) {
        self.baseURL = baseURL
        self.apiKey = apiKey

        let config = URLSessionConfiguration.default
        config.timeoutIntervalForRequest = 60
        config.timeoutIntervalForResource = 300
        config.httpAdditionalHeaders = [
            "Accept": "application/json",
            "Content-Type": "application/json",
        ]
        self.session = URLSession(configuration: config)

        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .custom { decoder in
            let container = try decoder.singleValueContainer()
            let dateString = try container.decode(String.self)

            let formatters: [DateFormatter] = {
                let iso8601 = DateFormatter()
                iso8601.dateFormat = "yyyy-MM-dd'T'HH:mm:ss.SSSZ"
                iso8601.locale = Locale(identifier: "en_US_POSIX")

                let iso8601NoMS = DateFormatter()
                iso8601NoMS.dateFormat = "yyyy-MM-dd'T'HH:mm:ssZ"
                iso8601NoMS.locale = Locale(identifier: "en_US_POSIX")

                let simple = DateFormatter()
                simple.dateFormat = "yyyy-MM-dd"
                simple.locale = Locale(identifier: "en_US_POSIX")

                return [iso8601, iso8601NoMS, simple]
            }()

            for formatter in formatters {
                if let date = formatter.date(from: dateString) {
                    return date
                }
            }
            throw DecodingError.dataCorruptedError(
                in: container,
                debugDescription: "Unable to parse date: \(dateString)"
            )
        }
        self.decoder = decoder
    }

    // MARK: - Core Request Method

    private func request<T: Decodable>(
        _ method: String,
        path: String,
        body: (any Encodable)? = nil,
        queryItems: [URLQueryItem]? = nil
    ) async throws -> T {
        guard var components = URLComponents(string: "\(baseURL)\(path)") else {
            throw APIError.invalidURL
        }

        if let queryItems, !queryItems.isEmpty {
            components.queryItems = queryItems
        }

        guard let url = components.url else {
            throw APIError.invalidURL
        }

        var request = URLRequest(url: url)
        request.httpMethod = method
        request.setValue("Bearer \(apiKey)", forHTTPHeaderField: "Authorization")

        if let body {
            request.httpBody = try JSONEncoder().encode(body)
            request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        }

        let (data, response) = try await session.data(for: request)

        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.unknown("Invalid response type")
        }

        switch httpResponse.statusCode {
        case 200...299:
            do {
                return try decoder.decode(T.self, from: data)
            } catch {
                throw APIError.decodingError(error.localizedDescription)
            }
        case 401:
            throw APIError.unauthorized
        case 403:
            throw APIError.forbidden
        case 404:
            throw APIError.notFound
        case 429:
            let retryAfter = httpResponse.value(forHTTPHeaderField: "Retry-After")
                .flatMap(Int.init)
            throw APIError.rateLimited(retryAfter: retryAfter)
        case 500...599:
            let message = (try? decoder.decode(APIEnvelope<String>.self, from: data))?.error?.message
                ?? "Internal server error"
            throw APIError.serverError(statusCode: httpResponse.statusCode, message: message)
        default:
            throw APIError.unknown("HTTP \(httpResponse.statusCode)")
        }
    }

    // MARK: - Tenants

    func listTenants() async throws -> [Tenant] {
        try await request("GET", path: "/api/v1/tenants")
    }

    func getTenant(id: String) async throws -> Tenant {
        try await request("GET", path: "/api/v1/tenants/\(id)")
    }

    func getTenantStats(tenantId: String) async throws -> TenantStats {
        try await request("GET", path: "/api/v1/tenants/\(tenantId)/stats")
    }

    // MARK: - Documents

    func listDocuments(tenantId: String, page: Int = 1, pageSize: Int = 50) async throws -> PaginatedResponse<Document> {
        try await request("GET", path: "/api/v1/tenants/\(tenantId)/documents", queryItems: [
            URLQueryItem(name: "page", value: String(page)),
            URLQueryItem(name: "page_size", value: String(pageSize)),
        ])
    }

    func getDocument(tenantId: String, documentId: String) async throws -> Document {
        try await request("GET", path: "/api/v1/tenants/\(tenantId)/documents/\(documentId)")
    }

    func uploadDocument(tenantId: String, fileURL: URL) async throws -> Document {
        guard var components = URLComponents(string: "\(baseURL)/api/v1/tenants/\(tenantId)/documents/upload") else {
            throw APIError.invalidURL
        }
        _ = components // silence unused warning

        let url = URL(string: "\(baseURL)/api/v1/tenants/\(tenantId)/documents/upload")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("Bearer \(apiKey)", forHTTPHeaderField: "Authorization")

        let boundary = UUID().uuidString
        request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")

        let fileData = try Data(contentsOf: fileURL)
        let filename = fileURL.lastPathComponent
        let mimeType = mimeTypeForPath(fileURL.pathExtension)

        var body = Data()
        body.append("--\(boundary)\r\n".data(using: .utf8)!)
        body.append("Content-Disposition: form-data; name=\"file\"; filename=\"\(filename)\"\r\n".data(using: .utf8)!)
        body.append("Content-Type: \(mimeType)\r\n\r\n".data(using: .utf8)!)
        body.append(fileData)
        body.append("\r\n--\(boundary)--\r\n".data(using: .utf8)!)

        request.httpBody = body

        let (data, response) = try await session.data(for: request)

        guard let httpResponse = response as? HTTPURLResponse,
              (200...299).contains(httpResponse.statusCode) else {
            throw APIError.serverError(
                statusCode: (response as? HTTPURLResponse)?.statusCode ?? 0,
                message: "Upload failed"
            )
        }

        return try decoder.decode(Document.self, from: data)
    }

    func deleteDocument(tenantId: String, documentId: String) async throws {
        let _: APIEnvelope<String> = try await request(
            "DELETE",
            path: "/api/v1/tenants/\(tenantId)/documents/\(documentId)"
        )
    }

    func ingestDocument(tenantId: String, documentId: String, options: IngestOptions? = nil) async throws -> Job {
        let body = IngestRequest(documentId: documentId, options: options)
        return try await request("POST", path: "/api/v1/tenants/\(tenantId)/ingest", body: body)
    }

    // MARK: - Wiki Pages

    func listPages(
        tenantId: String,
        type: PageType? = nil,
        tags: [String]? = nil,
        page: Int = 1,
        pageSize: Int = 100
    ) async throws -> PaginatedResponse<WikiPage> {
        var queryItems = [
            URLQueryItem(name: "page", value: String(page)),
            URLQueryItem(name: "page_size", value: String(pageSize)),
        ]
        if let type {
            queryItems.append(URLQueryItem(name: "type", value: type.rawValue))
        }
        if let tags, !tags.isEmpty {
            queryItems.append(URLQueryItem(name: "tags", value: tags.joined(separator: ",")))
        }
        return try await request("GET", path: "/api/v1/tenants/\(tenantId)/pages", queryItems: queryItems)
    }

    func getPage(tenantId: String, pageId: String) async throws -> WikiPage {
        try await request("GET", path: "/api/v1/tenants/\(tenantId)/pages/\(pageId)")
    }

    func getPageVersions(tenantId: String, pageId: String) async throws -> [PageVersion] {
        try await request("GET", path: "/api/v1/tenants/\(tenantId)/pages/\(pageId)/versions")
    }

    func searchPages(tenantId: String, query: String, type: PageType? = nil) async throws -> [SearchResult] {
        var queryItems = [URLQueryItem(name: "q", value: query)]
        if let type {
            queryItems.append(URLQueryItem(name: "type", value: type.rawValue))
        }
        return try await request("GET", path: "/api/v1/tenants/\(tenantId)/search", queryItems: queryItems)
    }

    // MARK: - Query / Chat

    func query(tenantId: String, request: QueryRequest) async throws -> QueryResult {
        try await self.request("POST", path: "/api/v1/tenants/\(tenantId)/query", body: request)
    }

    // MARK: - Graph

    func getGraph(tenantId: String) async throws -> GraphData {
        try await request("GET", path: "/api/v1/tenants/\(tenantId)/graph")
    }

    // MARK: - Lint

    func runLint(tenantId: String) async throws -> Job {
        try await request("POST", path: "/api/v1/tenants/\(tenantId)/lint")
    }

    func getLintReport(tenantId: String) async throws -> LintReport {
        try await request("GET", path: "/api/v1/tenants/\(tenantId)/lint")
    }

    func fixLintIssues(tenantId: String, issueIds: [String]) async throws -> Job {
        try await request(
            "POST",
            path: "/api/v1/tenants/\(tenantId)/lint/fix",
            body: ["issue_ids": issueIds]
        )
    }

    // MARK: - Jobs

    func listJobs(tenantId: String) async throws -> [Job] {
        try await request("GET", path: "/api/v1/tenants/\(tenantId)/jobs")
    }

    func getJob(tenantId: String, jobId: String) async throws -> Job {
        try await request("GET", path: "/api/v1/tenants/\(tenantId)/jobs/\(jobId)")
    }

    // MARK: - Costs

    func getCostSummary(tenantId: String, period: String = "month") async throws -> CostSummary {
        try await request("GET", path: "/api/v1/tenants/\(tenantId)/costs", queryItems: [
            URLQueryItem(name: "period", value: period),
        ])
    }

    // MARK: - Health

    func healthCheck() async throws -> Bool {
        let _: [String: String] = try await request("GET", path: "/api/v1/health")
        return true
    }

    // MARK: - Helpers

    private func mimeTypeForPath(_ ext: String) -> String {
        switch ext.lowercased() {
        case "pdf": return "application/pdf"
        case "md", "markdown": return "text/markdown"
        case "txt": return "text/plain"
        case "html", "htm": return "text/html"
        case "doc": return "application/msword"
        case "docx": return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        case "json": return "application/json"
        case "csv": return "text/csv"
        default: return "application/octet-stream"
        }
    }
}

// MARK: - Sendable conformance for use across actors

extension APIClient: Sendable {}
