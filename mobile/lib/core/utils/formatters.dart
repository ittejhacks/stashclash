import 'package:intl/intl.dart';

class Fmt {
  Fmt._();

  static final _inr = NumberFormat.currency(locale: 'en_IN', symbol: '₹', decimalDigits: 0);
  static final _inrDec = NumberFormat.currency(locale: 'en_IN', symbol: '₹', decimalDigits: 2);
  static final _compact = NumberFormat.compactCurrency(locale: 'en_IN', symbol: '₹', decimalDigits: 1);

  static String inr(num v) => _inr.format(v);
  static String inrDec(num v) => _inrDec.format(v);
  static String compact(num v) => _compact.format(v);
  static String pct(num v) => '${v >= 0 ? '+' : ''}${v.toStringAsFixed(1)}%';

  static String tierLabel(String t) {
    switch (t) {
      case 'broke_era': return 'Broke Era';
      case 'grinding': return 'Grinding';
      case 'building_different': return 'Building Different';
      case 'quietly_wealthy': return 'Quietly Wealthy';
      case 'legacy_mode': return 'Legacy Mode';
      default: return t;
    }
  }

  static String tierEmoji(String t) {
    switch (t) {
      case 'broke_era': return '💀';
      case 'grinding': return '🫡';
      case 'building_different': return '🧱';
      case 'quietly_wealthy': return '🤫';
      case 'legacy_mode': return '👑';
      default: return '🔥';
    }
  }

  static String tierVibe(String t) {
    switch (t) {
      case 'broke_era': return 'your vault is crying rn';
      case 'grinding': return 'respect the hustle';
      case 'building_different': return 'moves are being made';
      case 'quietly_wealthy': return 'silent flex activated';
      case 'legacy_mode': return 'generational behavior';
      default: return '';
    }
  }

  static String leagueLabel(String l) {
    switch (l) {
      case 'pocket': return 'Pocket League';
      case 'grind':  return 'Grind League';
      case 'hustle': return 'Hustle League';
      case 'builder': return 'Builder League';
      default: return l;
    }
  }

  static String leagueEmoji(String l) {
    switch (l) {
      case 'pocket': return '🪙';
      case 'grind':  return '⚡';
      case 'hustle': return '🔥';
      case 'builder': return '🏗️';
      default: return '🪙';
    }
  }

  static String timeAgo(String iso) {
    final dt = DateTime.tryParse(iso);
    if (dt == null) return '';
    final diff = DateTime.now().difference(dt);
    if (diff.inMinutes < 1) return 'just now';
    if (diff.inMinutes < 60) return '${diff.inMinutes}m ago';
    if (diff.inHours < 24) return '${diff.inHours}h ago';
    if (diff.inDays < 7) return '${diff.inDays}d ago';
    return DateFormat('d MMM').format(dt);
  }
}
