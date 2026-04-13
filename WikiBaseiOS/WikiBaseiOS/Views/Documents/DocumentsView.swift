import SwiftUI

struct DocumentsView: View {
    @Bindable var viewModel: DocumentsViewModel
    @Environment(APIClient.self) private var apiClient

    var body: some View {
        NavigationStack {
            Group {
                if !apiClient.isConnected {
                    notConnectedView
                } else if viewModel.isLoading && viewModel.documents.isEmpty {
                    loadingView
                } else if viewModel.documents.isEmpty {
                    emptyView
                } else {
                    documentList
                }
            }
            .navigationTitle("Documents")
            .navigationBarTitleDisplayMode(.large)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        viewModel.showUploadSheet = true
                        UIImpactFeedbackGenerator(style: .medium).impactOccurred()
                    } label: {
                        Image(systemName: "plus.circle.fill")
                            .symbolRenderingMode(.hierarchical)
                            .font(.title3)
                    }
                }
            }
            .task {
                await viewModel.loadDocuments()
            }
            .refreshable {
                await viewModel.refresh()
            }
            .sheet(isPresented: $viewModel.showUploadSheet) {
                UploadSheet(viewModel: viewModel)
            }
            .confirmationDialog(
                "Delete Document",
                isPresented: $viewModel.showDeleteConfirmation,
                presenting: viewModel.documentToDelete
            ) { document in
                Button("Delete \"\(document.displayName)\"", role: .destructive) {
                    Task { await viewModel.deleteDocument(document) }
                }
            } message: { document in
                Text("This will permanently delete \"\(document.displayName)\" and all associated wiki pages.")
            }
            .alert("Error", isPresented: .init(
                get: { viewModel.errorMessage != nil },
                set: { if !$0 { viewModel.errorMessage = nil } }
            )) {
                Button("OK") { viewModel.errorMessage = nil }
            } message: {
                if let error = viewModel.errorMessage {
                    Text(error)
                }
            }
        }
    }

    // MARK: - Document List

    private var documentList: some View {
        List {
            // Processing section
            if !viewModel.processingDocuments.isEmpty {
                Section {
                    ForEach(viewModel.processingDocuments) { doc in
                        DocumentRow(document: doc)
                    }
                } header: {
                    HStack(spacing: 6) {
                        ProgressView()
                            .scaleEffect(0.7)
                        Text("Processing")
                    }
                }
            }

            // Failed section
            if !viewModel.failedDocuments.isEmpty {
                Section("Failed") {
                    ForEach(viewModel.failedDocuments) { doc in
                        DocumentRow(document: doc)
                    }
                    .onDelete { indexSet in
                        for index in indexSet {
                            let doc = viewModel.failedDocuments[index]
                            viewModel.confirmDelete(doc)
                        }
                    }
                }
            }

            // Completed section
            if !viewModel.completedDocuments.isEmpty {
                Section("Completed (\(viewModel.completedDocuments.count))") {
                    ForEach(viewModel.completedDocuments) { doc in
                        DocumentRow(document: doc)
                    }
                    .onDelete { indexSet in
                        for index in indexSet {
                            let doc = viewModel.completedDocuments[index]
                            viewModel.confirmDelete(doc)
                        }
                    }
                }
            }
        }
        .listStyle(.insetGrouped)
    }

    private var loadingView: some View {
        VStack(spacing: 16) {
            ProgressView()
            Text("Loading documents...")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private var notConnectedView: some View {
        ContentUnavailableView {
            Label("Not Connected", systemImage: "wifi.slash")
        } description: {
            Text("Set your API endpoint in Settings to connect to a WikiBase server.")
        } actions: {
            NavigationLink(destination: SettingsView()) {
                Text("Open Settings")
            }
            .buttonStyle(.borderedProminent)
        }
    }

    private var emptyView: some View {
        ContentUnavailableView {
            Label("No Documents", systemImage: "doc.on.doc")
        } description: {
            Text("Upload documents to build your knowledge base.")
        } actions: {
            Button {
                viewModel.showUploadSheet = true
            } label: {
                Text("Upload Document")
            }
            .buttonStyle(.borderedProminent)
        }
    }
}

// MARK: - Document Row

struct DocumentRow: View {
    let document: Document

    var body: some View {
        HStack(spacing: 12) {
            // File icon
            Image(systemName: document.fileTypeIcon)
                .font(.title3)
                .foregroundStyle(statusColor)
                .frame(width: 36, height: 36)
                .background(statusColor.opacity(0.1))
                .clipShape(RoundedRectangle(cornerRadius: 8))

            // Info
            VStack(alignment: .leading, spacing: 4) {
                Text(document.displayName)
                    .font(.subheadline.weight(.medium))
                    .lineLimit(1)

                HStack(spacing: 8) {
                    Text(document.formattedFileSize)
                        .font(.caption2)
                        .foregroundStyle(.secondary)

                    if let pages = document.pageCount {
                        HStack(spacing: 2) {
                            Image(systemName: "book.pages")
                            Text("\(pages) pages")
                        }
                        .font(.caption2)
                        .foregroundStyle(.secondary)
                    }

                    if let date = document.createdAt {
                        Text(date, format: .dateTime.month(.abbreviated).day())
                            .font(.caption2)
                            .foregroundStyle(.tertiary)
                    }
                }
            }

            Spacer()

            // Status indicator
            statusView
        }
        .padding(.vertical, 2)
    }

    @ViewBuilder
    private var statusView: some View {
        switch document.status {
        case .pending:
            Image(systemName: "clock")
                .font(.caption)
                .foregroundStyle(.secondary)

        case .processing:
            ProgressRing(progress: document.progress ?? 0, size: 24)

        case .completed:
            Image(systemName: "checkmark.circle.fill")
                .font(.caption)
                .foregroundStyle(.green)

        case .failed:
            VStack(spacing: 2) {
                Image(systemName: "xmark.circle.fill")
                    .font(.caption)
                    .foregroundStyle(.red)
                if let error = document.errorMessage {
                    Text(error)
                        .font(.system(size: 8))
                        .foregroundStyle(.red)
                        .lineLimit(1)
                }
            }
        }
    }

    private var statusColor: Color {
        switch document.status {
        case .pending: .secondary
        case .processing: .blue
        case .completed: .green
        case .failed: .red
        }
    }
}
