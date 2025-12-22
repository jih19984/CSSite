# Generated manually

from django.db import migrations, models
import django.db.models.deletion
import pgvector.django


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Document',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(help_text='PDF 문서의 제목', max_length=500, verbose_name='문서 제목')),
                ('file', models.FileField(help_text='업로드된 PDF 파일', upload_to='documents/%Y/%m/%d/', verbose_name='PDF 파일')),
                ('file_name', models.CharField(help_text='원본 파일명', max_length=255, verbose_name='파일명')),
                ('file_size', models.IntegerField(blank=True, null=True, verbose_name='파일 크기 (bytes)')),
                ('page_count', models.IntegerField(blank=True, null=True, verbose_name='페이지 수')),
                ('extracted_text', models.TextField(blank=True, help_text='PDF에서 추출한 전체 텍스트', verbose_name='추출된 텍스트')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='생성일')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='수정일')),
            ],
            options={
                'verbose_name': 'PDF 문서',
                'verbose_name_plural': 'PDF 문서',
                'db_table': 'documents',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='DocumentSummary',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('level', models.CharField(choices=[('basic', 'Basic'), ('intermediate', 'Intermediate'), ('advanced', 'Advanced')], help_text='요약 난이도 (basic/intermediate/advanced)', max_length=20, verbose_name='난이도')),
                ('content', models.TextField(help_text='AI가 생성한 요약 텍스트', verbose_name='요약 내용')),
                ('embedding', pgvector.django.VectorField(blank=True, dimensions=1536, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='생성일')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='수정일')),
                ('document', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='summaries', to='documents.document', verbose_name='문서')),
            ],
            options={
                'verbose_name': '문서 요약',
                'verbose_name_plural': '문서 요약',
                'db_table': 'document_summaries',
                'ordering': ['level'],
                'unique_together': {('document', 'level')},
            },
        ),
        migrations.AddIndex(
            model_name='document',
            index=models.Index(fields=['-created_at'], name='documents_created_33f8e7_idx'),
        ),
    ]
