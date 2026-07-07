import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:uuid/uuid.dart';
import '../models/search_result.dart';
import '../services/ai_service.dart';
import 'process_provider.dart';

class SearchState {
  final String query;
  final List<SearchResult> results;
  final bool isSearching;
  final Set<String> selectedResultIds;
  final List<SavedSearchContext> savedContexts;
  final String? error;

  const SearchState({
    this.query = '',
    this.results = const [],
    this.isSearching = false,
    this.selectedResultIds = const {},
    this.savedContexts = const [],
    this.error,
  });

  SearchState copyWith({
    String? query,
    List<SearchResult>? results,
    bool? isSearching,
    Set<String>? selectedResultIds,
    List<SavedSearchContext>? savedContexts,
    String? error,
    bool clearError = false,
  }) {
    return SearchState(
      query: query ?? this.query,
      results: results ?? this.results,
      isSearching: isSearching ?? this.isSearching,
      selectedResultIds: selectedResultIds ?? this.selectedResultIds,
      savedContexts: savedContexts ?? this.savedContexts,
      error: clearError ? null : (error ?? this.error),
    );
  }
}

class SearchNotifier extends StateNotifier<SearchState> {
  final AIService _aiService;
  final _uuid = const Uuid();

  SearchNotifier(this._aiService) : super(const SearchState());

  Future<void> search(String query) async {
    if (query.trim().isEmpty) return;
    state = state.copyWith(
      query: query,
      isSearching: true,
      results: [],
      clearError: true,
    );

    try {
      final results = await _aiService.search(query: query);
      state = state.copyWith(
        results: results,
        isSearching: false,
      );
    } catch (e) {
      state = state.copyWith(
        isSearching: false,
        error: e.toString(),
      );
    }
  }

  void toggleResultSelection(String id) {
    final updated = Set<String>.from(state.selectedResultIds);
    if (updated.contains(id)) {
      updated.remove(id);
    } else {
      updated.add(id);
    }
    state = state.copyWith(selectedResultIds: updated);
  }

  void selectAll() {
    state = state.copyWith(
      selectedResultIds: state.results.map((r) => r.id).toSet(),
    );
  }

  void deselectAll() {
    state = state.copyWith(selectedResultIds: {});
  }

  void saveSelectedContext(String name) {
    final selected = state.results
        .where((r) => state.selectedResultIds.contains(r.id))
        .toList();
    if (selected.isEmpty) return;

    final context = SavedSearchContext(
      id: _uuid.v4(),
      name: name,
      query: state.query,
      results: selected,
      createdAt: DateTime.now(),
    );

    state = state.copyWith(
      savedContexts: [context, ...state.savedContexts],
      selectedResultIds: {},
    );
  }

  void deleteSavedContext(String id) {
    state = state.copyWith(
      savedContexts: state.savedContexts.where((c) => c.id != id).toList(),
    );
  }

  /// Build extra_context for passing saved search results to the agent.
  Map<String, dynamic> buildContextForAgent(String contextId) {
    final context = state.savedContexts.where((c) => c.id == contextId).firstOrNull;
    if (context == null) return {};
    return {
      'saved_search': context.name,
      'results': context.results.map((r) => r.toJson()).toList(),
    };
  }
}

final searchProvider = StateNotifierProvider<SearchNotifier, SearchState>((ref) {
  return SearchNotifier(ref.read(aiServiceProvider));
});
