import 'dart:async';
import 'dart:io';
import 'package:flutter/foundation.dart';
import 'ai_service.dart';

enum ProcessStatus { stopped, starting, running, error }

class ProcessManager extends ChangeNotifier {
  Process? _process;
  ProcessStatus _status = ProcessStatus.stopped;
  String? _errorMessage;
  final AIService _aiService;

  ProcessManager(this._aiService);

  ProcessStatus get status => _status;
  String? get errorMessage => _errorMessage;
  bool get isRunning => _status == ProcessStatus.running;

  /// Start the Python AI backend as a subprocess.
  Future<void> start() async {
    if (_status == ProcessStatus.running || _status == ProcessStatus.starting) {
      return;
    }

    _status = ProcessStatus.starting;
    _errorMessage = null;
    notifyListeners();

    try {
      // Locate the Python backend directory
      final backendDir = Directory(
        '${Directory.current.path}/../ai-service',
      );

      if (!backendDir.existsSync()) {
        throw Exception('AI 后端目录未找到: ${backendDir.path}');
      }

      _process = await Process.start(
        'python',
        ['worker.py'],
        workingDirectory: backendDir.path,
        mode: ProcessStartMode.normal,
      );

      _process!.stdout.transform(systemEncoding.decoder).listen((data) {
        debugPrint('[AI Backend] $data');
      });

      _process!.stderr.transform(systemEncoding.decoder).listen((data) {
        debugPrint('[AI Backend Error] $data');
      });

      _process!.exitCode.then((code) {
        debugPrint('[AI Backend] Process exited with code $code');
        _status = ProcessStatus.stopped;
        _process = null;
        notifyListeners();
      });

      // Poll health check until ready
      await _waitForReady(timeout: const Duration(seconds: 30));
    } catch (e) {
      _status = ProcessStatus.error;
      _errorMessage = e.toString();
      notifyListeners();
    }
  }

  Future<void> _waitForReady({required Duration timeout}) async {
    final deadline = DateTime.now().add(timeout);
    while (DateTime.now().isBefore(deadline)) {
      final healthy = await _aiService.healthCheck();
      if (healthy) {
        _status = ProcessStatus.running;
        notifyListeners();
        return;
      }
      await Future.delayed(const Duration(milliseconds: 500));
    }
    _status = ProcessStatus.error;
    _errorMessage = 'AI 后端启动超时';
    notifyListeners();
  }

  /// Stop the Python backend.
  Future<void> stop() async {
    if (_process != null) {
      _process!.kill(ProcessSignal.sigterm);
      _process = null;
    }
    _status = ProcessStatus.stopped;
    notifyListeners();
  }

  /// The stream of process status changes.
  Stream<ProcessStatus> get statusStream {
    final controller = StreamController<ProcessStatus>();
    addListener(() {
      controller.add(_status);
    });
    return controller.stream;
  }

  @override
  void dispose() {
    stop();
    super.dispose();
  }
}
