import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'dart:async';
import '../models/approval_request.dart';

class ApprovalState {
  final List<ApprovalRequest> pending;
  final Map<String, ApprovalRequest> history;
  final List<Map<String, dynamic>> whitelist;

  const ApprovalState({
    this.pending = const [],
    this.history = const {},
    this.whitelist = const [],
  });

  ApprovalState copyWith({
    List<ApprovalRequest>? pending,
    Map<String, ApprovalRequest>? history,
    List<Map<String, dynamic>>? whitelist,
  }) =>
      ApprovalState(
        pending: pending ?? this.pending,
        history: history ?? this.history,
        whitelist: whitelist ?? this.whitelist,
      );
}

class ApprovalNotifier extends StateNotifier<ApprovalState> {
  final StreamController<ApprovalRequest> _pendingController =
      StreamController<ApprovalRequest>.broadcast();

  Stream<ApprovalRequest> get onNewApproval => _pendingController.stream;

  ApprovalNotifier() : super(const ApprovalState());

  void addPending(ApprovalRequest request) {
    if (state.whitelist.any((w) => w['tool_name'] == request.toolName)) {
      // Auto-approve whitelisted tools
      final approved = request.copyWith(status: ApprovalStatus.approved);
      state = state.copyWith(
        history: {...state.history, request.id: approved},
      );
      return;
    }
    state = state.copyWith(
      pending: [...state.pending, request],
    );
    _pendingController.add(request);
  }

  void approve(String id) {
    final idx = state.pending.indexWhere((r) => r.id == id);
    if (idx < 0) return;
    final request = state.pending[idx].copyWith(status: ApprovalStatus.approved);
    final newPending = [...state.pending];
    newPending.removeAt(idx);
    state = state.copyWith(
      pending: newPending,
      history: {...state.history, id: request},
    );
  }

  void deny(String id) {
    final idx = state.pending.indexWhere((r) => r.id == id);
    if (idx < 0) return;
    final request = state.pending[idx].copyWith(status: ApprovalStatus.denied);
    final newPending = [...state.pending];
    newPending.removeAt(idx);
    state = state.copyWith(
      pending: newPending,
      history: {...state.history, id: request},
    );
  }

  void expire(String id) {
    final idx = state.pending.indexWhere((r) => r.id == id);
    if (idx < 0) return;
    final request = state.pending[idx].copyWith(status: ApprovalStatus.expired);
    final newPending = [...state.pending];
    newPending.removeAt(idx);
    state = state.copyWith(
      pending: newPending,
      history: {...state.history, id: request},
    );
  }

  void setWhitelist(List<Map<String, dynamic>> whitelist) {
    state = state.copyWith(whitelist: whitelist);
  }

  void addToWhitelist(String toolName, String pattern) {
    final item = {
      'id': '${toolName}_$pattern',
      'tool_name': toolName,
      'pattern': pattern,
    };
    state = state.copyWith(whitelist: [...state.whitelist, item]);
  }

  void removeFromWhitelist(String id) {
    state = state.copyWith(
      whitelist: state.whitelist.where((w) => w['id'] != id).toList(),
    );
  }

  @override
  void dispose() {
    _pendingController.close();
    super.dispose();
  }
}

final approvalProvider = StateNotifierProvider<ApprovalNotifier, ApprovalState>((ref) {
  return ApprovalNotifier();
});
