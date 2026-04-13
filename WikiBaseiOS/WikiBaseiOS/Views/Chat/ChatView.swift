import SwiftUI

struct ChatView: View {
    @Bindable var viewModel: ChatViewModel
    @FocusState private var isInputFocused: Bool

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                // Messages list
                ScrollViewReader { proxy in
                    ScrollView {
                        LazyVStack(spacing: 12) {
                            ForEach(viewModel.messages) { message in
                                MessageRow(message: message) {
                                    viewModel.showSources(for: message)
                                }
                                .id(message.id)
                            }
                        }
                        .padding(.horizontal)
                        .padding(.top, 8)
                        .padding(.bottom, 16)
                    }
                    .scrollDismissesKeyboard(.interactively)
                    .onChange(of: viewModel.messages.count) { _, _ in
                        withAnimation(.easeOut(duration: 0.2)) {
                            if let lastMessage = viewModel.messages.last {
                                proxy.scrollTo(lastMessage.id, anchor: .bottom)
                            }
                        }
                    }
                }

                Divider()

                // Tier selector + input
                VStack(spacing: 8) {
                    // Tier pills
                    HStack(spacing: 8) {
                        ForEach([QueryTier.fast, .standard, .deep], id: \.rawValue) { tier in
                            Button {
                                withAnimation(.snappy(duration: 0.2)) {
                                    viewModel.selectedTier = tier
                                }
                                UIImpactFeedbackGenerator(style: .light).impactOccurred()
                            } label: {
                                HStack(spacing: 4) {
                                    Image(systemName: tier.iconName)
                                        .font(.caption2)
                                    Text(tier.displayName)
                                        .font(.caption.weight(.medium))
                                }
                                .padding(.horizontal, 10)
                                .padding(.vertical, 5)
                                .background(
                                    viewModel.selectedTier == tier
                                        ? Color.accentColor.opacity(0.15)
                                        : Color(.tertiarySystemFill)
                                )
                                .foregroundStyle(
                                    viewModel.selectedTier == tier
                                        ? Color.accentColor
                                        : Color.secondary
                                )
                                .clipShape(Capsule())
                            }
                            .buttonStyle(.plain)
                        }
                        Spacer()
                    }
                    .padding(.horizontal)

                    // Input bar
                    HStack(alignment: .bottom, spacing: 8) {
                        TextField("Ask your knowledge base...", text: $viewModel.inputText, axis: .vertical)
                            .textFieldStyle(.plain)
                            .lineLimit(1...5)
                            .focused($isInputFocused)
                            .padding(.horizontal, 12)
                            .padding(.vertical, 8)
                            .background(Color(.tertiarySystemFill))
                            .clipShape(RoundedRectangle(cornerRadius: 20))
                            .onSubmit {
                                if viewModel.canSend {
                                    Task { await viewModel.sendQuery() }
                                }
                            }

                        Button {
                            UIImpactFeedbackGenerator(style: .medium).impactOccurred()
                            Task { await viewModel.sendQuery() }
                        } label: {
                            Group {
                                if viewModel.isQuerying {
                                    ProgressView()
                                        .tint(.white)
                                } else {
                                    Image(systemName: "arrow.up")
                                        .fontWeight(.semibold)
                                }
                            }
                            .frame(width: 32, height: 32)
                            .background(viewModel.canSend ? Color.accentColor : Color(.tertiarySystemFill))
                            .foregroundStyle(viewModel.canSend ? .white : .secondary)
                            .clipShape(Circle())
                        }
                        .disabled(!viewModel.canSend)
                    }
                    .padding(.horizontal)
                }
                .padding(.vertical, 8)
                .background(.bar)
            }
            .navigationTitle("Chat")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Menu {
                        Button(role: .destructive) {
                            viewModel.clearChat()
                        } label: {
                            Label("Clear Chat", systemImage: "trash")
                        }
                    } label: {
                        Image(systemName: "ellipsis.circle")
                    }
                }
            }
            .sheet(isPresented: $viewModel.showSourceSheet) {
                if let sources = viewModel.selectedSources {
                    SourceSheet(sources: sources)
                }
            }
        }
    }
}
