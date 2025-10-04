import csv
import os
from django.core.management.base import BaseCommand, CommandError
from django.utils.dateparse import parse_date
from django.db import transaction
from django.core.exceptions import ValidationError
from phones.models import Phone

class Command(BaseCommand):
    help = 'Imports phone data from a CSV file'
    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file')
        parser.add_argument('--clear', action='store_true', help='Clear database before import')
        parser.add_argument('--encoding', default='utf-8', help='Specify CSV file encoding')
    def handle(self, *args, **options):
        file_path = options['csv_file']
        if not os.path.isabs(file_path):
            file_path = os.path.join(os.getcwd(), file_path)
        if not os.path.exists(file_path):
            raise CommandError(f'File "{file_path}" not found.')
        self.stdout.write(self.style.NOTICE(f'Starting import from: {file_path}'))
        required_fields = {'id', 'name', 'price', 'image', 'release_date', 'lte_exists'}
        imported_count = 0
        try:
            with transaction.atomic():
                if options['clear']:
                    Phone.objects.all().delete()
                    self.stdout.write(self.style.WARNING('Database wiped clean before import.'))
                with open(file_path, newline='', encoding=options['encoding']) as csvfile:
                    reader = csv.DictReader(csvfile, delimiter=';')
                    if not required_fields.issubset(reader.fieldnames):
                        missing = required_fields - set(reader.fieldnames)
                        raise CommandError(f'Missing required CSV columns: {missing}')
                    for row in reader:
                        try:
                            price = float(row['price']) if row['price'] else 0
                            release_date = parse_date(row['release_date'])
                            lte_exists = row['lte_exists'].lower().strip() in ('true', '1', 't', 'yes', 'y', 'да') if \
                            row['lte_exists'] else False
                            Phone.objects.create(
                                id=row['id'],
                                name=row['name'],
                                price=price,
                                image=row['image'],
                                release_date=release_date,
                                lte_exists=lte_exists
                            )
                            imported_count += 1
                        except (ValueError, KeyError, ValidationError) as e:
                            self.stdout.write(self.style.ERROR(f'Skipping row due to error ({e}): {row}'))
                            continue
            self.stdout.write(self.style.SUCCESS(f'Successfully imported {imported_count} phones.'))
        except (IOError, csv.Error) as e:
            self.stdout.write(self.style.ERROR(f'An error occurred during import: {e}'))
