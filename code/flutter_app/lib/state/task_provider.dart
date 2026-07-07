import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/task_info.dart';
import 'chat_provider.dart';

enum TaskExecutionStatus { idle, running, completed, failed }

class TaskState {
  final List<TaskInfo> tasks;
  final TaskExecutionStatus executionStatus;
  final String? currentTask;
  final List<String> progressSteps;
  final int currentStepIndex;
  final TaskResult? lastResult;
  final String? error;

  const TaskState({
    this.tasks = const [],
    this.executionStatus = TaskExecutionStatus.idle,
    this.currentTask,
    this.progressSteps = const [],
    this.currentStepIndex = -1,
    this.lastResult,
    this.error,
  });

  TaskState copyWith({
    List<TaskInfo>? tasks,
    TaskExecutionStatus? executionStatus,
    String? currentTask,
    List<String>? progressSteps,
    int? currentStepIndex,
    TaskResult? lastResult,
    String? error,
    bool clearError = false,
    bool clearResult = false,
  }) {
    return TaskState(
      tasks: tasks ?? this.tasks,
      executionStatus: executionStatus ?? this.executionStatus,
      currentTask: currentTask ?? this.currentTask,
      progressSteps: progressSteps ?? this.progressSteps,
      currentStepIndex: currentStepIndex ?? this.currentStepIndex,
      lastResult: clearResult ? null : (lastResult ?? this.lastResult),
      error: clearError ? null : (error ?? this.error),
    );
  }
}

class TaskNotifier extends StateNotifier<TaskState> {
  final ChatNotifier _chatNotifier;

  TaskNotifier(this._chatNotifier) : super(const TaskState()) {
    _initTasks();
  }

  void _initTasks() {
    final tasks = TaskType.values.map((t) => TaskInfo.fromType(t)).toList();
    state = state.copyWith(tasks: tasks);
  }

  /// Execute a task and open chat with the result.
  Future<void> executeTask(TaskType taskType, Map<String, dynamic> params) async {
    state = state.copyWith(
      executionStatus: TaskExecutionStatus.running,
      currentTask: taskType.label,
      progressSteps: _progressStepsFor(taskType),
      currentStepIndex: 0,
      clearResult: true,
      clearError: true,
    );

    try {
      // Simulate progress through steps
      for (int i = 0; i < state.progressSteps.length; i++) {
        await Future.delayed(const Duration(milliseconds: 800));
        state = state.copyWith(currentStepIndex: i);
      }

      // Build query from task params
      final query = _buildQuery(taskType, params);
      final extraContext = params['extra_context'] as Map<String, dynamic>?;

      // Switch to chat with initial query
      _chatNotifier.createNewConversation();
      await _chatNotifier.sendMessage(query, extra: extraContext);

      state = state.copyWith(
        executionStatus: TaskExecutionStatus.completed,
        lastResult: TaskResult(
          taskType: taskType,
          status: 'completed',
        ),
      );
    } catch (e) {
      state = state.copyWith(
        executionStatus: TaskExecutionStatus.failed,
        error: e.toString(),
      );
    }
  }

  List<String> _progressStepsFor(TaskType taskType) {
    switch (taskType) {
      case TaskType.knowledgeAssistant:
        return ['搜索网络资料...', '检索本地知识库...', '生成思维导图...', '撰写学习文档...'];
      case TaskType.lessonPlan:
        return ['分析知识点结构...', '设计教学目标...', '编排教学步骤...', '生成教案文档...'];
      case TaskType.pptGeneration:
        return ['整理知识点要点...', '设计幻灯片结构...', '生成 PPT 文件...'];
      case TaskType.errorAnalysis:
        return ['识别错题类型...', '分析错误原因...', '生成分析报告...'];
      case TaskType.paperGeneration:
        return ['题库检索...', 'LLM 补题...', '组装试卷...', '生成解析...'];
    }
  }

  String _buildQuery(TaskType taskType, Map<String, dynamic> params) {
    switch (taskType) {
      case TaskType.knowledgeAssistant:
        return '请帮我整理「${params['knowledge_point']}」的学习文档';
      case TaskType.lessonPlan:
        return '请为「${params['knowledge_point']}」生成一份${params['hours'] ?? ""}课时的教案';
      case TaskType.pptGeneration:
        return '请为「${params['knowledge_point']}」生成一份讲解幻灯片';
      case TaskType.errorAnalysis:
        return '请分析以下错题：${params['content'] ?? ""}';
      case TaskType.paperGeneration:
        return '请生成一份试卷：${params['description'] ?? ""}';
    }
  }

  void cancelExecution() {
    state = state.copyWith(
      executionStatus: TaskExecutionStatus.idle,
      currentTask: null,
    );
  }

  void clearResult() {
    state = state.copyWith(clearResult: true);
  }
}

final taskProvider = StateNotifierProvider<TaskNotifier, TaskState>((ref) {
  return TaskNotifier(ref.read(chatProvider.notifier));
});
