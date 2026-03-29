import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/network/api_client.dart';
import '../../../shared/widgets/glass_card.dart';

class WrappedScreen extends ConsumerStatefulWidget {
  const WrappedScreen({super.key});
  @override
  ConsumerState<WrappedScreen> createState() => _WrappedScreenState();
}

class _WrappedScreenState extends ConsumerState<WrappedScreen> {
  bool _loading = true;
  Map<String, dynamic>? _data;

  @override
  void initState() { super.initState(); _fetch(); }

  Future<void> _fetch() async {
    try {
      final res = await ref.read(apiClientProvider).get('/wrapped');
      setState(() { _data = res; _loading = false; });
    } catch (_) {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Wrapped 🎁')),
      body: _loading
          ? const Center(child: CircularProgressIndicator(color: AppColors.violet))
          : _data == null
              ? Center(child: Text('No wrapped data yet', style: AppTypography.bodyMedium))
              : ListView(
                  padding: const EdgeInsets.all(20),
                  children: [
                    // Headline
                    GlassCard(
                      glowColor: AppColors.violet,
                      child: Column(children: [
                        Text('Your StashClash\nWrapped', textAlign: TextAlign.center, style: AppTypography.h1.copyWith(fontSize: 28)),
                        const SizedBox(height: 8),
                        Text('Cycle ${_data!['cycle_number'] ?? '?'}', style: AppTypography.label),
                      ]),
                    ).animate().fadeIn(duration: 500.ms).scale(begin: const Offset(0.9, 0.9)),
                    const SizedBox(height: 20),

                    // Stats
                    _WrappedStat(emoji: '💰', label: 'Total Saved', value: Fmt.inr(_data!['total_saved'] ?? 0), delay: 200),
                    _WrappedStat(emoji: '📈', label: 'Total Invested', value: Fmt.inr(_data!['total_invested'] ?? 0), delay: 350),
                    _WrappedStat(emoji: '🔥', label: 'Longest Streak', value: '${_data!['best_streak'] ?? 0} days', delay: 500),
                    _WrappedStat(emoji: '⚡', label: 'Drip Score', value: '${_data!['drip_score'] ?? 0}', delay: 650),
                    _WrappedStat(emoji: '🏆', label: 'Best Rank', value: '#${_data!['best_rank'] ?? '?'}', delay: 800),

                    const SizedBox(height: 24),
                    if (_data!['headline'] != null) ...[
                      GlassCard(
                        child: Text('"${_data!['headline']}"', textAlign: TextAlign.center, style: AppTypography.h3.copyWith(fontStyle: FontStyle.italic, color: AppColors.violet)),
                      ).animate().fadeIn(delay: 1000.ms, duration: 500.ms),
                    ],
                    const SizedBox(height: 32),
                  ],
                ),
    );
  }
}

class _WrappedStat extends StatelessWidget {
  final String emoji; final String label; final String value; final int delay;
  const _WrappedStat({required this.emoji, required this.label, required this.value, required this.delay});
  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 12),
    child: GlassCard(
      padding: const EdgeInsets.all(16),
      child: Row(children: [
        Text(emoji, style: const TextStyle(fontSize: 28)),
        const SizedBox(width: 16),
        Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(label, style: AppTypography.bodySmall),
          Text(value, style: AppTypography.numSmall),
        ])),
      ]),
    ),
  ).animate().fadeIn(delay: delay.ms, duration: 400.ms).slideX(begin: 0.2);
}
