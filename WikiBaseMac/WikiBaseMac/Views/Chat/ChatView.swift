import SwiftUI

struct ChatView: View {
    let apiClient: APIClient
    let tenantId: String

    @State private var viewModel: ChatViewModel
    @FocusState private var isInputFocused: Bool

    init(apiClient: APIClient, tenantId: String) {
        self.apiClient = apiClient
        self.tenantId = tenantId
        self._viewModel = State(initialValue: ChatViewModel(apiClient: apiClient, tenantId: tenantId))
    }

    var body: some View {
        VStack(spacing: 0) {
            chatHeader
            Divider()
            messageList
            Divider()
            inputArea
        }
        .background(Color(nsColor: .controlBackgroundColor))
        .onReceive(NotificationCenter.default.publisher(for: .newQuery)) { _ in
            isInputFocused = true
        }
    }

    // MARK: - Header

    private var chatHeader: some View {
        HStack {
            VStack(alignment: .leading, spacing: 2) {
                Text("Knowledge Base Chat")
                    .font(.headline)
                Text("Ask questions about your wiki")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }

            Spacer()

            tierPicker

            if viewModel.totalCost > 0 {
                CostDisplay(cost: viewModel.totalCost)
            }

            Button {
                viewModel.clearChat()
            } label: {
                Label("Clear", systemImage: "trash")
            }
            .buttonStyle(.bordered)
            .controlSize(.small)
        }
        .padding(.horizontal, 20)
        .padding(.vertical, 12)
        .background(.bar)
    }

    private var tierPicker: some View {
        Picker("Query Tier", selection: $viewModel.selectedTier) {
            ForEach([QueryTier.quick, .standard, .deep], id: \.self) { tier in
                Label(tier.displayName, systemImage: tier.iconName)
                    .tag(tier)
            }
        }
        .pickerStyle(.segmented)
        .frame(width: 220)
    }

    // MARK: - Messages

    private var messageList: some View {
        ScrollViewReader { proxy in
            ScrollView {
                LazyVStack(spacing: 16) {
                    ForEach(viewModel.messages) { message in
                        MessageBubble(message: message)
                            .id(message.id)
                            .contextMenu {
                                if message.role == .assistant {
                                    Button("Copy Answer") {
                                        NSPasteboard.general.clearContents()
                                        NSPasteboard.general.setString(message.content, forType: .string)
                                    }
                                    if message.queryResult != nil {
                                        Button("File as Analysis") {
                                            Task { await viewModel.fileAnswer(message) }
                                        }
                                    }
                                }
                            }
                    }
                }
                .padding(20)
            }
            .onChange(of: viewModel.messages.count) {
                if let lastMessage = viewModel.messages.last {
                    withAnimation(.easeOut(duration: 0.3)) {
                        proxy.scrollTo(lastMessage.id, anchor: .bottom)
                    }
                }
            }
        }
    }

    // MARK: - Input Area

    private var inputArea: some View {
        HStack(alignment: .bottom, spacing: 12) {
            TextField("Ask a question about your knowledge base...", text: $viewModel.inputText, axis: .vertical)
                .textFieldStyle(.plain)
                .lineLimit(1...6)
                .focused($isInputFocused)
                .onSubmit {
                    if !NSEvent.modifierFlags.contains(.shift) {
                        Task { await viewModel.sendQuery() }
                    }
                }
                .font(.body)

            Button {
                Task { await viewModel.sendQuery() }
            } label: {
                Group {
                    if viewModel.isQuerying {
                        ProgressView()
                            .controlSize(.small)
                    } else {
                        Image(systemName: "arrow.up.circle.fill")
                            .font(.title2)
                    }
                }
            }
            .buttonStyle(.plain)
            .foregroundStyle(viewModel.inputText.isEmpty ? Color.secondary : Color.accentColor)
            .disabled(viewModel.inputText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || viewModel.isQuerying)
            .keyboardShortcut(.return, modifiers: [])
        }
        .padding(16)
        .background(.bar)
    }
}
