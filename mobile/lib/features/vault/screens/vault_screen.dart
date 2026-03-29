import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/network/api_client.dart';
import '../../../shared/widgets/glass_card.dart';
import '../../dashboard/providers/dashboard_provider.dart';

class VaultScreen extends ConsumerWidget {
  const VaultScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final dash = ref.watch(dashboardProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Vault')),
      body: dash.when(
        loading: () => const Center(child: CircularProgressIndicator(color: AppColors.purple)),
        error: (e, _) => Center(child: Text('Error: $e')),
        data: (d) => ListView(
          padding: const EdgeInsets.all(20),
          children: [
            GlassCard(
              glowColor: AppColors.success,
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text('VAULT BALANCE', style: AppTypography.label),
                const SizedBox(height: 8),
                Text(Fmt.inr(d.vaultBalance), style: AppTypography.numLarge),
                const SizedBox(height: 8),
                Row(children: [
                  _Stat('Lifetime', Fmt.inr(d.totalSavedLifetime)),
                  const SizedBox(width: 24),
                  _Stat('Saves', '${d.saveCountCurrentCycle}'),
                  const SizedBox(width: 24),
                  _Stat('Streak', '${d.currentStreak} 🔥'),
                ]),
              ]),
            ),
            const SizedBox(height: 24),
            Text('RECENT TRANSACTIONS', style: AppTypography.label),
            const SizedBox(height: 12),
            FutureBuilder(
              future: ref.read(apiClientProvider).getList('/transactions', query: {'limit': '20'}),
              builder: (ctx, snap) {
                if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: AppColors.purple));
                final txs = snap.data ?? [];
                if (txs.isEmpty) return Center(child: Padding(padding: const EdgeInsets.all(32), child: Text('No transactions yet.\nStart saving!', textAlign: TextAlign.center, style: AppTypography.bodyMedium)));
                return Column(children: txs.map((tx) {
                  final type = tx['type'] ?? '';
                  final amt = (tx['amount'] ?? 0).toDouble();
                  final isWithdraw = type == 'withdrawal';
                  return Container(
                    margin: const EdgeInsets.only(bottom: 8),
                    padding: const EdgeInsets.all(14),
                    decoration: BoxDecoration(borderRadius: BorderRadius.circular(12), color: AppColors.surfaceLight),
                    child: Row(children: [
                      Text(_txIcon(type), style: const TextStyle(fontSize: 20)),
                      const SizedBox(width: 12),
                      Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        Text(_txLabel(type), style: AppTypography.bodyMedium.copyWith(color: AppColors.textPrimary)),
                        Text(Fmt.timeAgo(tx['created_at'] ?? ''), style: AppTypography.bodySmall),
                      ])),
                      Text('${isWithdraw ? '-' : '+'}${Fmt.inr(amt)}', style: AppTypography.numSmall.copyWith(fontSize: 14, color: isWithdraw ? AppColors.danger : AppColors.success)),
                    ]),
                  );
                }).toList());
              },
            ),
          ],
        ),
      ),
    );
  }

  String _txIcon(String t) => switch (t) { 'manual_save' => '💰', 'roundup' => '🔄', 'auto_sweep' => '🔁', 'withdrawal' => '💸', _ => '⚡' };
  String _txLabel(String t) => switch (t) { 'manual_save' => 'Manual save', 'roundup' => 'Round-up', 'auto_sweep' => 'Auto-sweep to invest', 'withdrawal' => 'Withdrawal', _ => t };
}

class _Stat extends StatelessWidget {
  final String label; final String value;
  const _Stat(this.label, this.value);
  @override
  Widget build(BuildContext context) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
    Text(label, style: AppTypography.bodySmall),
    Text(value, style: AppTypography.bodyMedium.copyWith(color: AppColors.textPrimary, fontWeight: FontWeight.w600)),
  ]);
}
