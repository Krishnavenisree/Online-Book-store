from django.core.management.base import BaseCommand
from bookstore.models import Category, Book
from django.utils.text import slugify
from decimal import Decimal
import datetime


class Command(BaseCommand):
    help = 'Populate the database with sample books and categories'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding sample data...')

        # ── Categories ────────────────────────────────────────────────────────
        categories_data = [
            ('Fiction',         'fiction',         '📖', 'Novels, stories and imaginative works'),
            ('Non-Fiction',     'non-fiction',     '📰', 'Real-world topics and factual books'),
            ('Technology',      'technology',      '💻', 'Programming, AI, and tech books'),
            ('Education',       'education',       '🎓', 'Textbooks and learning materials'),
            ('Self-Help',       'self-help',       '🌱', 'Personal growth and motivation'),
            ('Science',         'science',         '🔬', 'Physics, biology, chemistry and more'),
            ('History',         'history',         '🏛️', 'Historical events and biographies'),
            ('Business',        'business',        '💼', 'Entrepreneurship and finance'),
            ('Children',        'children',        '🧒', 'Books for young readers'),
            ('Mystery',         'mystery',         '🔍', 'Thrillers and detective stories'),
        ]
        cats = {}
        for name, slug, icon, desc in categories_data:
            cat, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'icon': icon, 'description': desc}
            )
            cats[slug] = cat
        self.stdout.write(self.style.SUCCESS(f'  ✅ {len(cats)} categories created'))

        # ── Books ─────────────────────────────────────────────────────────────
        books_data = [
            # (title, author, category_slug, description, price, rating, best_seller, new_arrival, featured, audiobook, cover_url)
            (
                'The Alchemist', 'Paulo Coelho', 'fiction',
                'A magical story about Santiago, an Andalusian shepherd boy, who yearns to travel in search of a worldly treasure. His quest will lead him to riches far different — and far more satisfying — than he ever imagined.',
                299, 4.8, True, False, True, False,
                'https://covers.openlibrary.org/b/id/8739161-L.jpg'
            ),
            (
                'Atomic Habits', 'James Clear', 'self-help',
                'A practical guide to building good habits and breaking bad ones. Tiny changes can lead to remarkable results — this book shows you exactly how.',
                499, 4.9, True, True, True, True,
                'https://covers.openlibrary.org/b/id/10516434-L.jpg'
            ),
            (
                'Clean Code', 'Robert C. Martin', 'technology',
                'A handbook of agile software craftsmanship. Every programmer should read this book to understand how to write clean, readable, and maintainable code.',
                599, 4.7, True, False, True, False,
                'https://covers.openlibrary.org/b/id/8091959-L.jpg'
            ),
            (
                'Sapiens', 'Yuval Noah Harari', 'history',
                'A brief history of humankind, from the Stone Age to the present day. Explores how Homo sapiens came to dominate the planet and shape our modern world.',
                450, 4.8, True, False, True, True,
                'https://covers.openlibrary.org/b/id/8760049-L.jpg'
            ),
            (
                'Harry Potter and the Philosopher\'s Stone', 'J.K. Rowling', 'fiction',
                'The magical first installment of the Harry Potter series, following an orphan boy who discovers he is a wizard and begins his education at Hogwarts School.',
                350, 4.9, True, False, True, False,
                'https://covers.openlibrary.org/b/id/10110415-L.jpg'
            ),
            (
                'Python Crash Course', 'Eric Matthes', 'technology',
                'A hands-on, project-based introduction to programming in Python. Perfect for beginners who want to learn Python quickly and start building real projects.',
                549, 4.6, False, True, True, False,
                'https://covers.openlibrary.org/b/id/12003830-L.jpg'
            ),
            (
                'Rich Dad Poor Dad', 'Robert T. Kiyosaki', 'business',
                'What the rich teach their kids about money that the poor and middle class do not! A classic personal finance book that challenges conventional thinking about wealth.',
                299, 4.5, True, False, False, True,
                'https://covers.openlibrary.org/b/id/9255783-L.jpg'
            ),
            (
                'Thinking, Fast and Slow', 'Daniel Kahneman', 'self-help',
                'Explores the two systems that drive the way we think — fast, intuitive thinking and slow, deliberate thinking — and how they shape our judgments and decisions.',
                420, 4.7, False, True, False, True,
                'https://covers.openlibrary.org/b/id/8291507-L.jpg'
            ),
            (
                'A Brief History of Time', 'Stephen Hawking', 'science',
                "From the Big Bang to black holes, Hawking explores the most profound questions about the universe in language accessible to readers with no scientific background.",
                380, 4.8, True, False, True, False,
                'https://covers.openlibrary.org/b/id/8752153-L.jpg'
            ),
            (
                'The Art of War', 'Sun Tzu', 'history',
                'An ancient Chinese military treatise dating from the 5th century BC. Considered one of the most important works on military strategy ever written, with modern applications in business and life.',
                199, 4.6, False, False, False, True,
                'https://covers.openlibrary.org/b/id/8281153-L.jpg'
            ),
            (
                'Introduction to Algorithms', 'Thomas H. Cormen', 'technology',
                'The definitive textbook on algorithms, covering a wide range of topics in depth. Used in universities around the world as the primary text for algorithm courses.',
                899, 4.7, False, True, False, False,
                'https://covers.openlibrary.org/b/id/8739091-L.jpg'
            ),
            (
                'The Great Gatsby', 'F. Scott Fitzgerald', 'fiction',
                "A masterpiece of American literature set in the Jazz Age, exploring themes of wealth, class, love, and the American Dream through the enigmatic Jay Gatsby's pursuit of Daisy.",
                249, 4.4, False, False, False, False,
                'https://covers.openlibrary.org/b/id/10220391-L.jpg'
            ),
            (
                'Zero to One', 'Peter Thiel', 'business',
                "Notes on startups, or how to build the future. Thiel argues that we should focus on creating new things rather than competing in existing markets.",
                399, 4.5, False, True, True, False,
                'https://covers.openlibrary.org/b/id/9248844-L.jpg'
            ),
            (
                'The Little Prince', 'Antoine de Saint-Exupéry', 'children',
                'A timeless classic about a young prince who travels the universe, gaining wisdom about life, love and human nature. Beautiful for readers of all ages.',
                199, 4.9, False, False, False, True,
                'https://covers.openlibrary.org/b/id/10452270-L.jpg'
            ),
            (
                'Deep Work', 'Cal Newport', 'self-help',
                "Rules for focused success in a distracted world. Newport argues that deep work — focused, uninterrupted concentration — is becoming increasingly rare and increasingly valuable.",
                399, 4.6, False, True, False, False,
                'https://covers.openlibrary.org/b/id/12532538-L.jpg'
            ),
            (
                'The Da Vinci Code', 'Dan Brown', 'mystery',
                'A gripping thriller that mixes art, religion, and conspiracy. Harvard symbologist Robert Langdon races through Paris to solve a murder mystery hidden in the works of Leonardo da Vinci.',
                320, 4.3, True, False, False, False,
                'https://covers.openlibrary.org/b/id/8631821-L.jpg'
            ),
        ]

        created = 0
        for title, author, cat_slug, desc, price, rating, best, new, feat, audio, cover in books_data:
            if not Book.objects.filter(title=title).exists():
                Book.objects.create(
                    title=title,
                    author=author,
                    category=cats.get(cat_slug),
                    description=desc,
                    price=Decimal(str(price)),
                    rating=Decimal(str(rating)),
                    cover_url=cover,
                    is_best_seller=best,
                    is_new_arrival=new,
                    is_featured=feat,
                    is_audiobook=audio,
                    stock=25,
                    pages=300,
                    language='English',
                    published_date=datetime.date(2020, 1, 1),
                )
                created += 1

        self.stdout.write(self.style.SUCCESS(f'  ✅ {created} books added'))
        self.stdout.write(self.style.SUCCESS('\n🎉 Sample data loaded successfully!'))
        self.stdout.write('   Visit http://127.0.0.1:8000 to see your bookstore.')
