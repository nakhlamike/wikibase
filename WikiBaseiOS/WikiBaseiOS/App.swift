import SwiftUI

@main
struct WikiBaseApp: App {
    @State private var server = WikiServerClient()

    var body: some Scene {
        WindowGroup {
            WikiTabView(server: server)
                .task { await server.autoConnect() }
        }
    }
}

// MARK: - Tab View

struct WikiTabView: View {
    let server: WikiServerClient
    @State private var selectedTab = 0

    var body: some View {
        TabView(selection: $selectedTab) {
            ChatTab(server: server)
                .tabItem { Label("Chat", systemImage: "bubble.left.and.text.bubble.right") }
                .tag(0)

            WikiTab(server: server)
                .tabItem { Label("Wiki", systemImage: "book.pages") }
                .tag(1)

            IngestTab(server: server)
                .tabItem { Label("Import", systemImage: "doc.badge.plus") }
                .tag(2)

            SearchTab(server: server)
                .tabItem { Label("Search", systemImage: "magnifyingglass") }
                .tag(3)

            ServerSettingsView(server: server)
                .tabItem { Label("Settings", systemImage: "gearshape") }
                .tag(4)
        }
    }
}

// MARK: - Chat

struct ChatTab: View {
    let server: WikiServerClient
    @State private var question = ""
    @State private var messages: [(role: String, text: String)] = []

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                if !server.isConnected {
                    connectionBanner
                }

                if messages.isEmpty {
                    Spacer()
                    VStack(spacing: 12) {
                        Image(systemName: "sparkles")
                            .font(.system(size: 48))
                            .foregroundStyle(.tertiary)
                        Text("Ask anything")
                            .font(.title2.bold())
                        Text("Powered by Claude Max via your Mac")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    Spacer()
                } else {
                    ScrollViewReader { proxy in
                        ScrollView {
                            LazyVStack(alignment: .leading, spacing: 16) {
                                ForEach(Array(messages.enumerated()), id: \.offset) { i, msg in
                                    HStack(alignment: .top, spacing: 10) {
                                        Image(systemName: msg.role == "user" ? "person.circle.fill" : "sparkles")
                                            .foregroundStyle(msg.role == "user" ? .blue : .purple)
                                        Text(msg.text)
                                            .textSelection(.enabled)
                                    }
                                    .id(i)
                                }
                            }
                            .padding()
                        }
                        .onChange(of: messages.count) { _, _ in
                            if let last = messages.indices.last {
                                withAnimation { proxy.scrollTo(last, anchor: .bottom) }
                            }
                        }
                    }
                }

                Divider()
                HStack(spacing: 10) {
                    TextField("Ask a question...", text: $question)
                        .textFieldStyle(.roundedBorder)
                        .disabled(server.isProcessing)
                        .onSubmit { Task { await send() } }

                    if server.isProcessing {
                        ProgressView().controlSize(.small)
                    } else {
                        Button { Task { await send() } } label: {
                            Image(systemName: "arrow.up.circle.fill").font(.title2)
                        }
                        .disabled(question.trimmingCharacters(in: .whitespaces).isEmpty || !server.isConnected)
                    }
                }
                .padding()
            }
            .navigationTitle("WikiBase")
        }
    }

    private var connectionBanner: some View {
        HStack {
            Image(systemName: "wifi.slash")
            Text("Not connected to Mac server")
                .font(.caption)
            Spacer()
            Button("Retry") { Task { await server.autoConnect() } }
                .font(.caption.bold())
        }
        .padding(.horizontal)
        .padding(.vertical, 8)
        .background(.orange.opacity(0.15))
    }

    private func send() async {
        let q = question.trimmingCharacters(in: .whitespaces)
        guard !q.isEmpty else { return }
        question = ""
        messages.append(("user", q))

        do {
            let result = try await server.query(q)
            messages.append(("assistant", result.answer))
        } catch {
            messages.append(("assistant", "Error: \(error.localizedDescription)"))
        }
    }
}

// MARK: - Wiki

struct WikiTab: View {
    let server: WikiServerClient
    @State private var pages: [[String: Any]] = []
    @State private var selectedContent: String?
    @State private var selectedTitle: String?
    @State private var showDetail = false

    var body: some View {
        NavigationStack {
            List {
                ForEach(Array(pages.enumerated()), id: \.offset) { _, page in
                    let title = page["title"] as? String ?? "Untitled"
                    let type = page["type"] as? String ?? ""

                    Button {
                        selectedTitle = title
                        selectedContent = page["content"] as? String ?? ""
                        showDetail = true
                    } label: {
                        HStack {
                            Image(systemName: iconFor(type))
                                .foregroundStyle(colorFor(type))
                                .frame(width: 24)
                            VStack(alignment: .leading) {
                                Text(title).font(.headline)
                                Text(type.capitalized).font(.caption).foregroundStyle(.secondary)
                            }
                        }
                    }
                }
            }
            .navigationTitle("Wiki (\(pages.count))")
            .task { await loadPages() }
            .refreshable { await loadPages() }
            .sheet(isPresented: $showDetail) {
                NavigationStack {
                    ScrollView {
                        Text(selectedContent ?? "")
                            .textSelection(.enabled)
                            .padding()
                            .frame(maxWidth: .infinity, alignment: .leading)
                    }
                    .navigationTitle(selectedTitle ?? "Page")
                    .toolbar {
                        ToolbarItem(placement: .topBarTrailing) {
                            Button("Done") { showDetail = false }
                        }
                    }
                }
            }
        }
    }

    private func loadPages() async {
        pages = (try? await server.getPages()) ?? []
    }

    func iconFor(_ type: String) -> String {
        switch type {
        case "sources": "doc.text"; case "entities": "person.2"
        case "concepts": "lightbulb"; case "analyses": "chart.bar"
        default: "doc"
        }
    }

    func colorFor(_ type: String) -> Color {
        switch type {
        case "sources": .blue; case "entities": .orange
        case "concepts": .green; case "analyses": .purple
        default: .gray
        }
    }
}

// MARK: - Ingest

struct IngestTab: View {
    let server: WikiServerClient
    @State private var isImporting = false
    @State private var isProcessing = false
    @State private var status = ""

    var body: some View {
        NavigationStack {
            VStack(spacing: 24) {
                Spacer()
                Image(systemName: "doc.badge.plus").font(.system(size: 56)).foregroundStyle(.blue)
                Text("Import a Document").font(.title2.bold())
                Text("Your Mac will process it with Claude and build wiki pages.")
                    .font(.subheadline).foregroundStyle(.secondary)
                    .multilineTextAlignment(.center).padding(.horizontal, 32)

                Button { isImporting = true } label: {
                    Label("Choose File", systemImage: "folder")
                        .frame(maxWidth: .infinity).frame(height: 44)
                }
                .buttonStyle(.borderedProminent).padding(.horizontal, 48)
                .disabled(server.isProcessing || !server.isConnected)

                if server.isProcessing {
                    ProgressView()
                    Text("Processing on your Mac...").font(.caption).foregroundStyle(.secondary)
                }
                if !status.isEmpty && !server.isProcessing {
                    Text(status).font(.callout).foregroundStyle(.green)
                }
                Spacer()
            }
            .navigationTitle("Import")
            .fileImporter(isPresented: $isImporting, allowedContentTypes: [.item],
                          allowsMultipleSelection: true) { result in
                if case .success(let urls) = result {
                    for url in urls { Task { await ingest(url) } }
                }
            }
        }
    }

    private func ingest(_ url: URL) async {
        _ = url.startAccessingSecurityScopedResource()
        defer { url.stopAccessingSecurityScopedResource() }
        isProcessing = true
        status = "Uploading \(url.lastPathComponent)..."
        do {
            let data = try Data(contentsOf: url)
            let count = try await server.ingestFile(data: data, filename: url.lastPathComponent)
            status = "Created \(count) wiki pages from \(url.lastPathComponent)"
        } catch {
            status = "Error: \(error.localizedDescription)"
        }
        isProcessing = false
    }
}

// MARK: - Search

struct SearchTab: View {
    let server: WikiServerClient
    @State private var query = ""
    @State private var results: [[String: Any]] = []

    var body: some View {
        NavigationStack {
            List {
                if results.isEmpty && !query.isEmpty {
                    ContentUnavailableView("No Results", systemImage: "magnifyingglass")
                }
                ForEach(Array(results.enumerated()), id: \.offset) { _, page in
                    VStack(alignment: .leading, spacing: 4) {
                        Text(page["title"] as? String ?? "").font(.headline)
                        Text((page["type"] as? String ?? "").capitalized)
                            .font(.caption).foregroundStyle(.secondary)
                    }
                }
            }
            .navigationTitle("Search")
            .searchable(text: $query, prompt: "Search wiki")
            .onChange(of: query) { _, q in
                guard !q.isEmpty else { results = []; return }
                Task { results = (try? await server.search(q)) ?? [] }
            }
        }
    }
}

// MARK: - Settings

struct ServerSettingsView: View {
    @Bindable var server: WikiServerClient

    var body: some View {
        NavigationStack {
            Form {
                Section("Mac Server") {
                    TextField("Server URL", text: $server.serverURL)
                        .textContentType(.URL)
                        .autocapitalization(.none)
                        .keyboardType(.URL)

                    HStack {
                        Circle()
                            .fill(server.isConnected ? .green : .red)
                            .frame(width: 10, height: 10)
                        Text(server.isConnected ? "Connected" : "Not Connected")
                    }

                    Button("Reconnect") {
                        Task { await server.autoConnect() }
                    }
                }

                if !server.connectionMethod.isEmpty {
                    Section("Connection") {
                        Text("Method: \(server.connectionMethod)")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                }

                Section {
                    Text("Uses your Claude Max subscription via your Mac. $0 cost.\n\nOn your Mac, double-click 'Start WikiBase Server.command'.\nOn same WiFi, it auto-connects. For remote, paste the tunnel URL above.")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            }
            .navigationTitle("Settings")
        }
    }
}
