import SwiftUI

@main
struct WikiBaseMacApp: App {
    @State private var engine = LocalWikiEngine()

    var body: some Scene {
        WindowGroup {
            LocalContentView(engine: engine)
        }
        .windowStyle(.titleBar)
        .windowToolbarStyle(.unified(showsTitle: true))
        .defaultSize(width: 1100, height: 750)
        .commands {
            CommandGroup(after: .newItem) {
                Button("New Query") {
                    NotificationCenter.default.post(name: .newQuery, object: nil)
                }
                .keyboardShortcut("n", modifiers: [.command, .shift])
            }
        }
    }
}

// MARK: - Main View (fully local, no backend)

struct LocalContentView: View {
    let engine: LocalWikiEngine

    @State private var selectedTab = "chat"
    @State private var question = ""
    @State private var chatHistory: [(role: String, text: String)] = []
    @State private var pages: [WikiPageLocal] = []
    @State private var searchQuery = ""
    @State private var selectedPage: WikiPageLocal?
    @State private var isImporting = false

    var body: some View {
        NavigationSplitView {
            sidebar
        } detail: {
            detail
        }
        .navigationTitle("WikiBase")
        .onAppear { refreshPages() }
        .fileImporter(isPresented: $isImporting,
                      allowedContentTypes: [.plainText, .pdf, .data],
                      allowsMultipleSelection: false) { result in
            if case .success(let urls) = result, let url = urls.first {
                Task { await ingestFile(url) }
            }
        }
    }

    // MARK: - Sidebar

    private var sidebar: some View {
        List(selection: $selectedTab) {
            Section("Main") {
                Label("Chat", systemImage: "bubble.left.and.text.bubble.right")
                    .tag("chat")
                Label("Wiki", systemImage: "book.pages")
                    .tag("wiki")
            }

            Section("Wiki Pages (\(pages.count))") {
                ForEach(pages) { page in
                    Button {
                        selectedPage = page
                        selectedTab = "page"
                    } label: {
                        Label(page.title, systemImage: iconForType(page.type))
                            .lineLimit(1)
                    }
                    .buttonStyle(.plain)
                }
            }

            Section {
                Button {
                    isImporting = true
                } label: {
                    Label("Import Document", systemImage: "doc.badge.plus")
                }
                .buttonStyle(.plain)

                Button {
                    NSWorkspace.shared.open(engine.baseDir)
                } label: {
                    Label("Open Wiki Folder", systemImage: "folder")
                }
                .buttonStyle(.plain)
            }
        }
        .listStyle(.sidebar)
        .frame(minWidth: 220)
    }

    // MARK: - Detail

    @ViewBuilder
    private var detail: some View {
        switch selectedTab {
        case "chat":
            chatView
        case "wiki":
            wikiListView
        case "page":
            if let page = selectedPage {
                pageDetailView(page)
            }
        default:
            chatView
        }
    }

    // MARK: - Chat

    private var chatView: some View {
        VStack(spacing: 0) {
            if chatHistory.isEmpty {
                Spacer()
                VStack(spacing: 12) {
                    Image(systemName: "sparkles")
                        .font(.system(size: 48))
                        .foregroundStyle(.tertiary)
                    Text("Ask anything about your knowledge base")
                        .font(.title3)
                        .foregroundStyle(.secondary)
                    Text("Powered by Claude Max — \(pages.count) wiki pages loaded")
                        .font(.caption)
                        .foregroundStyle(.tertiary)
                }
                Spacer()
            } else {
                ScrollViewReader { proxy in
                    ScrollView {
                        LazyVStack(alignment: .leading, spacing: 16) {
                            ForEach(Array(chatHistory.enumerated()), id: \.offset) { i, msg in
                                HStack(alignment: .top, spacing: 12) {
                                    Image(systemName: msg.role == "user" ? "person.circle.fill" : "sparkles")
                                        .foregroundStyle(msg.role == "user" ? .blue : .purple)
                                        .font(.title3)
                                    Text(msg.text)
                                        .textSelection(.enabled)
                                        .frame(maxWidth: .infinity, alignment: .leading)
                                }
                                .id(i)
                            }
                        }
                        .padding()
                    }
                    .onChange(of: chatHistory.count) { _, _ in
                        if let last = chatHistory.indices.last {
                            proxy.scrollTo(last, anchor: .bottom)
                        }
                    }
                }
            }

            Divider()

            HStack(spacing: 12) {
                TextField("Ask a question...", text: $question)
                    .textFieldStyle(.plain)
                    .font(.body)
                    .onSubmit { Task { await sendQuery() } }
                    .disabled(engine.isProcessing)

                if engine.isProcessing {
                    ProgressView()
                        .controlSize(.small)
                } else {
                    Button(action: { Task { await sendQuery() } }) {
                        Image(systemName: "arrow.up.circle.fill")
                            .font(.title2)
                    }
                    .buttonStyle(.plain)
                    .disabled(question.trimmingCharacters(in: .whitespaces).isEmpty)
                }
            }
            .padding()
        }
    }

    // MARK: - Wiki List

    private var wikiListView: some View {
        VStack {
            if pages.isEmpty {
                ContentUnavailableView {
                    Label("No Wiki Pages", systemImage: "book.pages")
                } description: {
                    Text("Import a document to get started")
                } actions: {
                    Button("Import Document") { isImporting = true }
                        .buttonStyle(.borderedProminent)
                }
            } else {
                List(pages) { page in
                    Button {
                        selectedPage = page
                        selectedTab = "page"
                    } label: {
                        HStack {
                            Image(systemName: iconForType(page.type))
                                .foregroundStyle(colorForType(page.type))
                                .frame(width: 24)
                            VStack(alignment: .leading) {
                                Text(page.title).font(.headline)
                                Text(page.type).font(.caption).foregroundStyle(.secondary)
                            }
                        }
                    }
                    .buttonStyle(.plain)
                }
            }
        }
        .navigationTitle("Wiki Pages")
    }

    // MARK: - Page Detail

    private func pageDetailView(_ page: WikiPageLocal) -> some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                HStack {
                    Image(systemName: iconForType(page.type))
                        .foregroundStyle(colorForType(page.type))
                    Text(page.title)
                        .font(.largeTitle.bold())
                }

                Text(page.type.capitalized)
                    .font(.caption)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 2)
                    .background(.blue.opacity(0.1))
                    .clipShape(Capsule())

                Divider()

                if let content = try? String(contentsOf: page.url, encoding: .utf8) {
                    Text(content)
                        .textSelection(.enabled)
                        .font(.body)
                } else {
                    Text("Unable to read file")
                        .foregroundStyle(.secondary)
                }
            }
            .padding()
            .frame(maxWidth: .infinity, alignment: .leading)
        }
    }

    // MARK: - Actions

    private func sendQuery() async {
        let q = question.trimmingCharacters(in: .whitespaces)
        guard !q.isEmpty else { return }
        question = ""
        chatHistory.append((role: "user", text: q))

        do {
            let result = try await engine.query(q)
            chatHistory.append((role: "assistant", text: result.answer))
        } catch {
            chatHistory.append((role: "assistant", text: "Error: \(error.localizedDescription)"))
        }
    }

    private func ingestFile(_ url: URL) async {
        do {
            _ = url.startAccessingSecurityScopedResource()
            defer { url.stopAccessingSecurityScopedResource() }
            let result = try await engine.ingest(fileURL: url)
            chatHistory.append((role: "assistant",
                                text: "Ingested \(result.filename) — created \(result.pagesCreated) wiki pages."))
            refreshPages()
        } catch {
            chatHistory.append((role: "assistant", text: "Ingest failed: \(error.localizedDescription)"))
        }
    }

    private func refreshPages() {
        pages = (try? engine.listPages()) ?? []
    }

    private func iconForType(_ type: String) -> String {
        switch type {
        case "sources": "doc.text"
        case "entities": "person.2"
        case "concepts": "lightbulb"
        case "analyses": "chart.bar"
        default: "doc"
        }
    }

    private func colorForType(_ type: String) -> Color {
        switch type {
        case "sources": .blue
        case "entities": .orange
        case "concepts": .green
        case "analyses": .purple
        default: .gray
        }
    }
}

// MARK: - Notifications

extension Notification.Name {
    static let newQuery = Notification.Name("com.wikibase.mac.newQuery")
    static let navigateToPage = Notification.Name("com.wikibase.mac.navigateToPage")
}
