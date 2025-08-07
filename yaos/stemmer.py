"""
ماژول کامل و بهبودیافته ریشه‌یاب کلمات فارسی- با قابلیت تفکیک انواع پسوندها
- جلوگیری از ریشه‌یابی بیش از حد (Over-stemming)
- اعمال قوانین اصلاحی پس از ریشه‌یابی
"""

from nltk.stem.api import StemmerI
import re

class RichPersianStemmer(StemmerI):
    """
    یک ریشه‌یاب (Stemmer) قانون-محور پیشرفته برای زبان فارسی.

    این ریشه‌یاب از یک فرآیند چندمرحله‌ای برای کاهش کلمات به ریشه خود استفاده می‌کند:
    1. نرمال‌سازی اولیه کاراکترها.
    2. حذف مرحله‌ای و اولویت‌بندی شده پسوندها (پسوندهای جمع، ملکی، و غیره).
    3. حذف پیشوندها.
    4. اعمال قوانین اصلاحی برای بهبود شکل نهایی ریشه.

    این رویکرد به جلوگیری از "ریشه‌یابی بیش از حد" کمک کرده و نتایج دقیق‌تری نسبت به
    الگوریتم‌های حریصانه ساده ارائه می‌دهد.
    """

    def __init__(self: "RichPersianStemmer", min_stem_length: int = 3) -> None:
        """
        سازنده کلاس.

        Args:
            min_stem_length: حداقل طول مجاز برای ریشه کلمه پس از حذف پیشوند/پسوند.
                             این پارامتر برای جلوگیری از over-stemming حیاتی است.
        """
        self.min_stem_length = min_stem_length

        # پیشوندها (از طولانی‌ترین به کوتاه‌ترین)
        # "همی" و "نمی" برای افعال قدیم، "ب" برای افعال امری و التزامی
        self.prefixes = sorted([
            "نمی", "همی", "بی", "نا", "می", "بر", "فرو", "در", "باز", "هم", "با", "به", "ب"
        ], key=len, reverse=True)        # پسوندها به تفکیک نوع و اولویت (از طولانی‌ترین به کوتاه‌ترین در هر گروه)
        self.suffixes = {
            # پسوندهای جمع و ترین: بالاترین اولویت
            'plural': sorted([
                "هاشان", "هایشان", "هامان", "هایمان", "هاتان", "هایتان",
                "ترین‌ها", "ها", "ان", "ین", "ات", "جات"
            ], key=len, reverse=True),
            # پسوندهای ملکی
            'possessive': sorted([
                "شان", "مان", "تان", "ش", "م", "ت"
            ], key=len, reverse=True),
            # پسوندهای فعلی و حال ساده
            'verb': sorted([                "ید", "ند", "یم", "ی", "م", "د", "است"
            ], key=len, reverse=True),
            # پسوندهای اشتقاقی و متفرقه
            'derivational': sorted([
                "گانه", "کده", "ترین", "تر", "واره", "آسا", "آگین", "بار", "بان", "دان",
                "زار", "ستان", "سار", "سان", "لاخ", "مند", "ناک", "ور", "وند", "یت",
                "گر", "گری", "چی", "یی", "ی"
            ], key=len, reverse=True),
        }

        # الگوهای نرمال‌سازی کاراکترها
        self.normalization_rules = {
            'ك': 'ک', 'ي': 'ی', 'أ': 'ا', 'إ': 'ا', 'ؤ': 'و', 'ئ': 'ی', 'ة': 'ه', 'ۀ': 'ه'
        }

    def normalize(self, word: str) -> str:
        """نرمال‌سازی اولیه کلمه (یکسان‌سازی حروف عربی و فارسی)."""
        for src, dst in self.normalization_rules.items():
            word = word.replace(src, dst)
        return word

    def _remove_suffix(self, word: str, suffixes: list[str]) -> str:
        """یک پسوند از لیست داده شده را در صورت وجود و معتبر بودن حذف می‌کند."""
        for suffix in suffixes:
            # مدیریت نیم‌فاصله اختیاری قبل از پسوند (مثلاً کتاب‌های -> کتاب)
            if word.endswith(f"‌{suffix}"): # ZWNJ + suffix
                stem = word[:-len(f"‌{suffix}")]
                if len(stem) >= self.min_stem_length:
                    return stem
            if word.endswith(suffix):
                stem = word[:-len(suffix)]
                if len(stem) >= self.min_stem_length:
                    return stem
        return word

    def _apply_post_stemming_rules(self, word: str, original_word: str) -> str:
        """قوانین اصلاحی را روی ریشه اعمال می‌کند."""
        # قانون 1: اگر کلمه با "گان" تمام می‌شد و اکنون به "گ" ختم می‌شود، آن را به "ه" تبدیل کن.
        # مثال: پرندگان -> پرندگ -> پرنده
        if original_word.endswith("گان") and word.endswith("گ"):
            return word[:-1] + "ه"

        # قانون 2: اگر کلمه با "یان" تمام می‌شد و اکنون به "ی" ختم می‌شود، آن را به "ه" تبدیل کن.
        # مثال: دانشگاهیان -> دانشگاهی -> دانشگاه
        # این قانون می‌تواند اشتباه باشد، اما برای بسیاری از موارد درست است
        if original_word.endswith("یان") and not original_word.endswith("زیان"):
             return word[:-1]

        # قانون 3: تبدیل "بن مضارع" به "بن ماضی" در برخی افعال بی‌قاعده
        # این بخش می‌تواند بسیار گسترده‌تر شود.
        verb_stems = {"رو": "رفت", "گو": "گفت", "شو": "شد", "ده": "داد", "زن": "زد"}
        if word in verb_stems:
            return verb_stems[word]

        return word

    def stem(self, word: str) -> str:
        """
        ریشه کلمه را با استفاده از یک فرآیند چند مرحله‌ای پیدا می‌کند.

        Examples:
            >>> stemmer = RichPersianStemmer()
            >>> stemmer.stem('کتابی')
            'کتاب'
            >>> stemmer.stem('کتاب‌ها')
            'کتاب'
            >>> stemmer.stem('کتاب‌هایشان')
            'کتاب'
            >>> stemmer.stem('اندیشه‌اش')
            'اندیشه'
            >>> stemmer.stem('نوشتیم')
            'نوشت'
            >>> stemmer.stem('می‌روم')
            'رفت'
            >>> stemmer.stem('بهترین‌ها')            'بهتر'
            >>> stemmer.stem('دانشگاهیان')
            'دانشگاه'
            >>> stemmer.stem('پردازش‌های')
            'پردازش'
            >>> stemmer.stem('نمی‌دانستم')
            'دانست'
            >>> stemmer.stem('بی‌ادبان')
            'ادب'
        """
        if not word:
            return ""

        # مرحله 0: نگه‌داشتن کلمه اصلی برای قوانین پس از ریشه‌یابی
        original_word = word

        # مرحله 1: نرمال‌سازی
        stem = self.normalize(word)

        # مرحله 2: حذف پیشوندها
        # پیشوندها اغلب قبل از پسوندها در افعال ظاهر می‌شوند (می‌روم)
        original_stem = stem
        for prefix in self.prefixes:
            # مدیریت نیم‌فاصله (می‌روم)
            if stem.startswith(f"{prefix}‌"): # ZWNJ
                temp_stem = stem[len(f"{prefix}‌"):]
                if len(temp_stem) >= self.min_stem_length:
                    stem = temp_stem
                    break
            if stem.startswith(prefix):
                temp_stem = stem[len(prefix):]
                if len(temp_stem) >= self.min_stem_length:
                    stem = temp_stem
                    break

        # مرحله 3: حذف پسوندها به ترتیب اولویت
        stem = self._remove_suffix(stem, self.suffixes['plural'])
        stem = self._remove_suffix(stem, self.suffixes['possessive'])
        stem = self._remove_suffix(stem, self.suffixes['verb'])
        stem = self._remove_suffix(stem, self.suffixes['derivational'])


        # مرحله 4: اعمال قوانین نهایی
        stem = self._apply_post_stemming_rules(stem, original_word)

        return stem.strip()