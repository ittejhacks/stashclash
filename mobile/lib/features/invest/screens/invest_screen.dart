import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/network/api_client.dart';
import '../../../shared/models/models.dart';
import '../../../shared/widgets/glass_card.dart';
import '../../../shared/widgets/stash_button.dart';
import '../../dashboard/providers/dashboard_provider.dart';
import '../widgets/ai_suggestion_sheet.dart';

final fundsProvider = FutureProvider.autoDispose<List<FundModel>>((ref) async {
  final api = ref.read(apiClientProvider);
  final list = await api.getList('/funds');
  return list.map((e) => FundModel.fromJson(e)).toList();
});

class InvestScreen extends ConsumerWidget {
  const InvestScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final funds = ref.watch(fundsProvider);
    final dash = ref.watch(dashboardProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Invest'),
        actions: [
          TextButton.icon(
            icon: const Icon(Icons.auto_awesome, size: 18, color: AppColors.violet),
            label: Text('AI Pick', style: AppTypography.pill.copyWith(color: AppColors.violet)),
            onPressed: () => showModalBottomSheet(context: context, isScrollControlled: true, backgroundColor: Colors.transparent, builder: (_) => const AiSuggestionSheet()),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          // Portfolio summary
          dash.when(
            loading: () => const SizedBox.shrink(),
            error: (_, __) => const SizedBox.shrink(),
            data: (d) => GlassCard(
              child: Row(children: [
                Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text('INVESTED', style: AppTypography.label),
                  const SizedBox(height: 4),
                  Text(Fmt.inr(d.totalInvested), style: AppTypography.numMedium),
                ])),
                Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text('CURRENT', style: AppTypography.label),
                  const SizedBox(height: 4),
                  Text(Fmt.inr(d.portfolioCurrentValue), style: AppTypography.numMedium),
                ])),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
                  decoration: BoxDecoration(borderRadius: BorderRadius.circular(999), color: (d.portfolioReturnsPct >= 0 ? AppColors.success : AppColors.danger).withOpacity(0.12)),
                  child: Text(Fmt.pct(d.portfolioReturnsPct), style: AppTypography.pill.copyWith(color: d.portfolioReturnsPct >= 0 ? AppColors.success : AppColors.danger)),
                ),
              ]),
            ),
          ),
          const SizedBox(height: 24),
          Text('MUTUAL FUNDS', style: AppTypography.label),
          const SizedBox(height: 12),
          funds.when(
            loading: () => const Center(child: CircularProgressIndicator(color: AppColors.purple)),
            error: (e, _) => Text('Error: $e'),
            data: (list) => Column(children: list.asMap().entries.map((entry) {
              final f = entry.value;
              return Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: _FundTile(fund: f, ref: ref).animate().fadeIn(delay: (entry.key * 50).ms, duration: 300.ms),
              );
            }).toList()),
          ),
        ],
      ),
    );
  }
}

class _FundTile extends StatelessWidget {
  final FundModel fund;
  final WidgetRef ref;
  const _FundTile({required this.fund, required this.ref});

  @override
  Widget build(BuildContext context) {
    final riskColor = switch (fund.riskLevel) { 'low' => AppColors.success, 'high' => AppColors.danger, _ => AppColors.warning };

    return GestureDetector(
      onTap: () => _showInvestSheet(context),
      child: GlassCard(
        padding: const EdgeInsets.all(16),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Expanded(child: Text(fund.name, style: AppTypography.bodyLarge.copyWith(fontWeight: FontWeight.w600))),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
              decoration: BoxDecoration(borderRadius: BorderRadius.circular(999), color: riskColor.withOpacity(0.12)),
              child: Text(fund.riskLevel.toUpperCase(), style: AppTypography.pill.copyWith(color: riskColor, fontSize: 10)),
            ),
          ]),
          const SizedBox(height: 6),
          Text(fund.description, style: AppTypography.bodySmall, maxLines: 2),
          const SizedBox(height: 10),
          Row(children: [
            _ReturnChip('1Y', fund.return1y),
            const SizedBox(width: 10),
            _ReturnChip('3Y', fund.return3y),
            const Spacer(),
            Text('NAV ₹${fund.nav.toStringAsFixed(2)}', style: AppTypography.bodySmall),
          ]),
        ]),
      ),
    );
  }

  void _showInvestSheet(BuildContext ctx) {
    final ctrl = TextEditingController();
    bool loading = false;
    showModalBottomSheet(
      context: ctx,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => StatefulBuilder(builder: (context, setState) {
        return Container(
          padding: EdgeInsets.only(bottom: MediaQuery.of(context).viewInsets.bottom),
          decoration: const BoxDecoration(color: AppColors.surface, borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
          child: Padding(
            padding: const EdgeInsets.fromLTRB(24, 16, 24, 32),
            child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
              Center(child: Container(width: 40, height: 4, decoration: BoxDecoration(borderRadius: BorderRadius.circular(2), color: AppColors.cardBorder))),
              const SizedBox(height: 20),
              Text('Invest in ${fund.name}', style: AppTypography.h3),
              const SizedBox(height: 4),
              Text('NAV: ₹${fund.nav.toStringAsFixed(2)} · ${fund.riskLevel} risk', style: AppTypography.bodySmall),
              const SizedBox(height: 20),
              TextField(controller: ctrl, style: AppTypography.numMedium, keyboardType: TextInputType.number, decoration: const InputDecoration(hintText: '₹ amount')),
              const SizedBox(height: 24),
              StashButton(label: 'Invest Now 📈', loading: loading, onPressed: () async {
                final amt = double.tryParse(ctrl.text);
                if (amt == null || amt <= 0) return;
                setState(() => loading = true);
                try {
                  await ref.read(apiClientProvider).post('/investments', data: {'fund_id': fund.id, 'amount': amt, 'type': 'lumpsum'});
                  ref.invalidate(dashboardProvider);
                  if (context.mounted) Navigator.pop(context);
                } catch (e) {
                  if (context.mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
                }
                setState(() => loading = false);
              }),
            ]),
          ),
        );
      }),
    );
  }
}

class _ReturnChip extends StatelessWidget {
  final String label; final double value;
  const _ReturnChip(this.label, this.value);
  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
    decoration: BoxDecoration(borderRadius: BorderRadius.circular(999), color: AppColors.surfaceLight),
    child: Text('$label: ${value.toStringAsFixed(1)}%', style: AppTypography.pill.copyWith(color: AppColors.success)),
  );
}
