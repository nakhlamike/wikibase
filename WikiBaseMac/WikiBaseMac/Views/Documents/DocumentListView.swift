import SwiftUI

struct DocumentListView: View {
    let apiClient: APIClient
    let tenantId: String

    @State private var viewModel: DocumentsViewModel
    @State private var showingUpload = false
    @State private var selectedDocumentId: String?

    init(apiClient: APIClient, tenantId: String) {
        self.apiClient = apiClient
        self.tenantId = tenantId
        self._viewModel = State(initialValue: DocumentsViewModel(apiClient: apiClient, tenantId: tenantId))
    }

    var body: some View {
        VStack(spacing: 0) {
            documentToolbar
            Divider()

            if viewModel.isLoading && viewModel.documents.isEmpty {
                ProgressView("Loading documents...")
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
            } else if viewModel.documents.isEmpty {
                emptyState
            } else {
                documentTable
            }
        }
        .task {
            await viewModel.loadDocuments()
        }
        .sheet(isPresented: $showingUpload) {
            UploadView(viewModel: viewModel)
        }
    }

    // MARK: - Toolbar

    private var documentToolbar: some View {
        HStack(spacing: 12) {
            Text("Documents")
                .font(.headline)

            Spacer()

            // Filter by status
            Picker("Status", selection: $viewModel.filterStatus) {
                Text("All Statuses").tag(nil as DocumentStatus?)
                ForEach(DocumentStatus.allCases, id: \.self) { status in
                    Label(status.displayName, systemImage: status.iconName)
                        .tag(status as DocumentStatus?)
                }
            }
            .frame(width: 160)

            // Sort order
            Picker("Sort", selection: $viewModel.sortOrder) {
                ForEach(DocumentsViewModel.SortOrder.allCases, id: \.self) { order in
                    Text(order.rawValue).tag(order)
                }
            }
            .frame(width: 160)

            Button {
                Task { await viewModel.refresh() }
            } label: {
                Label("Refresh", systemImage: "arrow.clockwise")
            }
            .buttonStyle(.bordered)
            .controlSize(.small)

            Button {
                showingUpload = true
            } label: {
                Label("Upload", systemImage: "arrow.up.doc")
            }
            .buttonStyle(.borderedProminent)
            .controlSize(.small)
        }
        .padding(.horizontal, 20)
        .padding(.vertical, 12)
        .background(.bar)
    }

    // MARK: - Document Table

    private var documentTable: some View {
        VStack(spacing: 0) {
            List(viewModel.sortedDocuments, selection: $selectedDocumentId) { doc in
                HStack(spacing: 12) {
                    StatusBadge(status: doc.status)
                        .frame(width: 90, alignment: .leading)

                    HStack(spacing: 8) {
                        Image(systemName: fileIcon(for: doc.mimeType))
                            .foregroundStyle(.secondary)
                        VStack(alignment: .leading, spacing: 1) {
                            Text(doc.originalFilename)
                                .font(.subheadline)
                                .lineLimit(1)
                            if let meta = doc.metadata, let title = meta.title, title != doc.originalFilename {
                                Text(title)
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                                    .lineLimit(1)
                            }
                        }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)

                    Text(doc.formattedSize)
                        .font(.subheadline.monospaced())
                        .foregroundStyle(.secondary)
                        .frame(width: 70, alignment: .trailing)

                    Text(shortMimeType(doc.mimeType))
                        .font(.caption)
                        .padding(.horizontal, 6)
                        .padding(.vertical, 2)
                        .background(.quaternary, in: Capsule())
                        .frame(width: 60)

                    Text(doc.createdAt, style: .relative)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .frame(width: 100, alignment: .trailing)

                    HStack(spacing: 4) {
                        if doc.status == .pending || doc.status == .failed {
                            Button("Ingest") {
                                Task { await viewModel.ingestDocument(doc) }
                            }
                            .buttonStyle(.bordered)
                            .controlSize(.mini)
                        }

                        Button {
                            Task { await viewModel.deleteDocument(doc) }
                        } label: {
                            Image(systemName: "trash")
                                .foregroundStyle(.red)
                        }
                        .buttonStyle(.plain)
                    }
                    .frame(width: 100, alignment: .trailing)
                }
                .tag(doc.id)
            }
            .alternatingRowBackgrounds(.enabled)

            // Ingest progress overlay
            if let job = viewModel.ingestJob, job.status == .running {
                IngestProgressView(job: job)
                    .padding()
            }
        }
    }

    // MARK: - Empty State

    private var emptyState: some View {
        VStack(spacing: 20) {
            Spacer()
            Image(systemName: "doc.on.doc")
                .font(.system(size: 48))
                .foregroundStyle(.secondary)

            Text("No Documents Yet")
                .font(.title2.bold())

            Text("Upload source documents to build your knowledge base.\nSupported formats: PDF, Markdown, TXT, HTML, DOC, DOCX")
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)

            Button {
                showingUpload = true
            } label: {
                Label("Upload Document", systemImage: "arrow.up.doc")
            }
            .buttonStyle(.borderedProminent)
            .controlSize(.large)

            Spacer()
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    // MARK: - Helpers

    private func fileIcon(for mimeType: String) -> String {
        switch mimeType {
        case let t where t.contains("pdf"): return "doc.richtext"
        case let t where t.contains("markdown") || t.contains("text"): return "doc.text"
        case let t where t.contains("html"): return "globe"
        case let t where t.contains("json"): return "curlybraces"
        case let t where t.contains("word") || t.contains("doc"): return "doc.fill"
        default: return "doc"
        }
    }

    private func shortMimeType(_ mimeType: String) -> String {
        switch mimeType {
        case "application/pdf": return "PDF"
        case "text/markdown": return "MD"
        case "text/plain": return "TXT"
        case "text/html": return "HTML"
        case "application/json": return "JSON"
        case "text/csv": return "CSV"
        case let t where t.contains("word"): return "DOCX"
        default: return mimeType.components(separatedBy: "/").last?.uppercased() ?? "FILE"
        }
    }
}
