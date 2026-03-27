"""
Ultra-Professional PDF Generator for UNIGOM Reports
Design exceptionnel avec style corporate moderne
"""

import os
import io
from datetime import datetime, date
from typing import List, Dict, Optional
from fastapi import HTTPException
from sqlalchemy.orm import Session
import logging

# Importations PDF
try:
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm, inch
    from reportlab.lib.colors import HexColor, black, white, grey
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.platypus.tableofcontents import TableOfContents
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
    from reportlab.pdfgen import canvas
    from reportlab.lib import colors
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    logging.warning("ReportLab non installé - PDF export indisponible")

logger = logging.getLogger(__name__)

# Palette de couleurs professionnelle UNIGOM
UNIGOM_COLORS = {
    'primary': HexColor('#1a365d'),      # Bleu marine profond
    'secondary': HexColor('#2c5282'),     # Bleu moyen
    'accent': HexColor('#3182ce'),        # Bleu vif
    'light': HexColor('#e6f3ff'),         # Bleu très clair
    'dark': HexColor('#0f172a'),          # Noir bleuté
    'success': HexColor('#059669'),       # Vert succès
    'warning': HexColor('#d97706'),       # Orange warning
    'danger': HexColor('#dc2626'),        # Rouge danger
    'grey_light': HexColor('#f8fafc'),    # Gris très clair
    'grey_medium': HexColor('#64748b'),   # Gris moyen
    'grey_dark': HexColor('#334155'),     # Gris foncé
}

class UNIGOMPDFGenerator:
    """Générateur PDF ultra-professionnel pour UNIGOM"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        
    def setup_custom_styles(self):
        """Configure les styles personnalisés ultra-professionnels"""
        # Style titre principal
        self.styles.add(ParagraphStyle(
            name='UNIGOMTitle',
            parent=self.styles['Title'],
            fontSize=28,
            spaceAfter=30,
            spaceBefore=20,
            textColor=UNIGOM_COLORS['primary'],
            alignment=TA_CENTER,
            fontName='Helvetica-Bold',
            borderWidth=0,
            borderColor=None
        ))
        
        # Style sous-titre
        self.styles.add(ParagraphStyle(
            name='UNIGOMSubtitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            spaceBefore=15,
            textColor=UNIGOM_COLORS['secondary'],
            alignment=TA_CENTER,
            fontName='Helvetica',
            borderWidth=0
        ))
        
        # Style en-tête de section
        self.styles.add(ParagraphStyle(
            name='UNIGOMSection',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=15,
            spaceBefore=20,
            textColor=UNIGOM_COLORS['primary'],
            fontName='Helvetica-Bold',
            borderWidth=0,
            leftIndent=0,
            borderBottomWidth=2,
            borderBottomColor=UNIGOM_COLORS['accent']
        ))
        
        # Style contenu normal
        self.styles.add(ParagraphStyle(
            name='UNIGOMNormal',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=8,
            spaceBefore=6,
            textColor=UNIGOM_COLORS['dark'],
            alignment=TA_JUSTIFY,
            fontName='Helvetica',
            leading=14
        ))
        
        # Style pied de page
        self.styles.add(ParagraphStyle(
            name='UNIGOMFooter',
            parent=self.styles['Normal'],
            fontSize=9,
            spaceAfter=3,
            spaceBefore=3,
            textColor=UNIGOM_COLORS['grey_medium'],
            alignment=TA_CENTER,
            fontName='Helvetica-Oblique'
        ))
        
        # Style cellules de tableau
        self.styles.add(ParagraphStyle(
            name='UNIGOMTableHeader',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=white,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold',
            leading=14
        ))
        
        self.styles.add(ParagraphStyle(
            name='UNIGOMTableCell',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=UNIGOM_COLORS['dark'],
            alignment=TA_LEFT,
            fontName='Helvetica',
            leading=12
        ))

    def create_header_footer(self, canvas_obj, doc):
        """Crée un en-tête et pied de page professionnels"""
        canvas_obj.saveState()
        
        # En-tête avec bandeau couleur
        canvas_obj.setFillColor(UNIGOM_COLORS['primary'])
        canvas_obj.rect(0, doc.pagesize[1] - 80, doc.pagesize[0], 80, fill=True, stroke=False)
        
        # Logo UNIGOM (texte stylisé)
        canvas_obj.setFillColor(white)
        canvas_obj.setFont("Helvetica-Bold", 24)
        canvas_obj.drawString(2*cm, doc.pagesize[1] - 45, "UNIGOM")
        canvas_obj.setFont("Helvetica", 12)
        canvas_obj.drawString(2*cm, doc.pagesize[1] - 25, "Système de Gestion Biométrique")
        
        # Ligne de séparation
        canvas_obj.setStrokeColor(UNIGOM_COLORS['accent'])
        canvas_obj.setLineWidth(3)
        canvas_obj.line(0, doc.pagesize[1] - 80, doc.pagesize[0], doc.pagesize[1] - 80)
        
        # Pied de page
        canvas_obj.setFillColor(UNIGOM_COLORS['grey_light'])
        canvas_obj.rect(0, 0, doc.pagesize[0], 40, fill=True, stroke=False)
        
        canvas_obj.setFillColor(UNIGOM_COLORS['grey_medium'])
        canvas_obj.setFont("Helvetica", 9)
        canvas_obj.drawString(2*cm, 20, f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M:%S')}")
        canvas_obj.drawRightString(doc.pagesize[0] - 2*cm, 20, f"Page {canvas_obj.getPageNumber()}")
        
        canvas_obj.restoreState()

    def create_header_footer_landscape(self, canvas_obj, doc):
        """Crée un en-tête et pied de page professionnels pour mode paysage"""
        canvas_obj.saveState()
        
        # En-tête avec bandeau couleur (adapté pour paysage)
        canvas_obj.setFillColor(UNIGOM_COLORS['primary'])
        canvas_obj.rect(0, doc.pagesize[1] - 70, doc.pagesize[0], 70, fill=True, stroke=False)
        
        # Logo UNIGOM (texte stylisé pour paysage)
        canvas_obj.setFillColor(white)
        canvas_obj.setFont("Helvetica-Bold", 24)
        canvas_obj.drawString(2*cm, doc.pagesize[1] - 35, "Système de Gestion Biométrique UNIGOM")
        
        # Ligne de séparation
        canvas_obj.setStrokeColor(UNIGOM_COLORS['accent'])
        canvas_obj.setLineWidth(2)
        canvas_obj.line(0, doc.pagesize[1] - 50, doc.pagesize[0], doc.pagesize[1] - 50)
        
        # Pied de page (adapté pour paysage)
        canvas_obj.setFillColor(UNIGOM_COLORS['grey_light'])
        canvas_obj.rect(0, 0, doc.pagesize[0], 30, fill=True, stroke=False)
        
        canvas_obj.setFillColor(UNIGOM_COLORS['grey_medium'])
        canvas_obj.setFont("Helvetica", 8)
        canvas_obj.drawString(2*cm, 15, f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M:%S')}")
        canvas_obj.drawRightString(doc.pagesize[0] - 2*cm, 15, f"Page {canvas_obj.getPageNumber()}")
        
        canvas_obj.restoreState()

    def generate_attendance_report_pdf(self, 
                                     report_data: Dict,
                                     output_path: Optional[str] = None) -> bytes:
        """Générer un rapport de présence PDF ultra-professionnel COMPLET en mode paysage"""
        
        if not REPORTLAB_AVAILABLE:
            raise HTTPException(status_code=500, detail="ReportLab non installé")
        
        # Buffer pour le PDF
        buffer = io.BytesIO()
        
        # Création du document en mode PAYSAGE pour meilleur agencement
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),  # MODE PAYSAGE
            rightMargin=1.2*cm,
            leftMargin=1.2*cm,
            topMargin=6*cm,  # Réduit car titre plus court
            bottomMargin=2.5*cm
        )
        
        # Contenu du document
        story = []
        
        # Page de titre professionnelle (plus d'espace)
        story.append(Spacer(1, 1*cm))
        story.append(Paragraph("RAPPORT COMPLET DE PRÉSENCE", self.styles['UNIGOMTitle']))
        story.append(Paragraph(f"Période du {report_data.get('start_date', 'N/A')} au {report_data.get('end_date', 'N/A')}", 
                              self.styles['UNIGOMSubtitle']))
        story.append(Spacer(1, 1.2*cm))
        
        # Statistiques principales en mode paysage (plus large et mieux espacé)
        stats = report_data.get('statistics', {})
        if stats:
            # Tableau de statistiques horizontal pour mode paysage
            stats_data = [
                ['Total Employés', 'Présents', 'Absents', 'Retards', 'Sans Pointage', 'Taux Présence'],
                [
                    str(stats.get('total_employees', 0)),
                    str(stats.get('present', 0)),
                    str(stats.get('absent', 0)),
                    str(stats.get('late', 0)),
                    str(stats.get('no_attendance', 0)),
                    f"{self._calculate_percentage(stats.get('present', 0), stats.get('total_employees', 0))}%"
                ]
            ]
            
            stats_table = Table(stats_data, colWidths=[3.5*cm, 3.5*cm, 3.5*cm, 3.5*cm, 3.5*cm, 3.5*cm])
            stats_table.setStyle(TableStyle([
                # En-tête
                ('BACKGROUND', (0, 0), (-1, 0), UNIGOM_COLORS['primary']),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                
                # Ligne de données
                ('BACKGROUND', (0, 1), (-1, 1), UNIGOM_COLORS['light']),
                ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 1), (-1, 1), 11),
                ('ALIGN', (0, 1), (-1, 1), 'CENTER'),
                
                # Bordures
                ('GRID', (0, 0), (-1, -1), 1, UNIGOM_COLORS['grey_medium']),
                ('LINEBELOW', (0, 0), (-1, 0), 2, UNIGOM_COLORS['accent']),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            story.append(stats_table)
            story.append(Spacer(1, 1.5*cm))
        
        # Section 1: Détail des présences (tableau optimisé pour paysage)
        records = report_data.get('records', [])
        if records:
            story.append(Paragraph("DÉTAIL DES PRÉSENCES", self.styles['UNIGOMSection']))
            
            # En-tête du tableau optimisé pour mode paysage
            headers = ['ID', 'Employé', 'Département', 'Date', 'Arrivée', 'Départ', 'Statut', 'Device']
            table_data = [headers]
            
            # Données (plus de lignes en mode paysage)
            for record in records[:45]:  # Plus de lignes en mode paysage
                row = [
                    str(record.get('id', 'N/A')),
                    record.get('employee_name', 'N/A')[:25] + '...' if len(record.get('employee_name', '')) > 25 else record.get('employee_name', 'N/A'),
                    record.get('employee_department', 'N/A')[:18] + '...' if len(record.get('employee_department', '')) > 18 else record.get('employee_department', 'N/A'),
                    record.get('date', 'N/A'),
                    record.get('time_in', 'N/A'),
                    record.get('time_out', 'N/A'),
                    self._get_status_badge(record.get('status', 'N/A')),
                    record.get('device_id', 'N/A')[:12] + '...' if len(record.get('device_id', '')) > 12 else record.get('device_id', 'N/A')
                ]
                table_data.append(row)
            
            # Création du tableau avec design optimisé pour mode paysage (plus large - date corrigée)
            detail_table = Table(table_data, colWidths=[1.2*cm, 4.5*cm, 2.8*cm, 2.8*cm, 1.8*cm, 1.8*cm, 2.2*cm, 2.3*cm])
            detail_table.setStyle(TableStyle([
                # En-tête
                ('BACKGROUND', (0, 0), (-1, 0), UNIGOM_COLORS['primary']),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                
                # Corps du tableau
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (1, 1), (1, -1), 'LEFT'),
                ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
                
                # Couleurs alternées pour la lisibilité
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [UNIGOM_COLORS['grey_light'], white]),
                
                # Bordures professionnelles
                ('GRID', (0, 0), (-1, -1), 0.5, UNIGOM_COLORS['grey_medium']),
                ('LINEBELOW', (0, 0), (-1, 0), 1, UNIGOM_COLORS['accent']),
                
                # Padding optimisé pour plus d'espace
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            story.append(detail_table)
            if len(records) > 45:
                story.append(Paragraph(f"... et {len(records) - 45} autres enregistrements", self.styles['UNIGOMNormal']))
            story.append(Spacer(1, 1.2*cm))
        
        # Section 2: Absences (tableau optimisé)
        absences = report_data.get('absences', [])
        if absences:
            story.append(Paragraph("ABSENCES DU JOUR", self.styles['UNIGOMSection']))
            
            abs_data = [['ID', 'Employé', 'Département', 'Date', 'Device', 'Notes']]
            for abs_record in absences[:30]:  # Plus de lignes en mode paysage
                abs_data.append([
                    str(abs_record.get('id', 'N/A')),
                    abs_record.get('employee_name', 'N/A')[:25] + '...' if len(abs_record.get('employee_name', '')) > 25 else abs_record.get('employee_name', 'N/A'),
                    abs_record.get('employee_department', 'N/A')[:18] + '...' if len(abs_record.get('employee_department', '')) > 18 else abs_record.get('employee_department', 'N/A'),
                    abs_record.get('absence_date', 'N/A'),
                    abs_record.get('device_id', 'N/A')[:12] + '...' if len(abs_record.get('device_id', '')) > 12 else abs_record.get('device_id', 'N/A'),
                    abs_record.get('notes', 'N/A')[:50] + '...' if len(abs_record.get('notes', '')) > 50 else abs_record.get('notes', 'N/A')
                ])
            
            abs_table = Table(abs_data, colWidths=[1.2*cm, 4.2*cm, 2.6*cm, 2.8*cm, 2.2*cm, 5.5*cm])
            abs_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), UNIGOM_COLORS['danger']),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (1, 1), (1, -1), 'LEFT'),
                ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [UNIGOM_COLORS['grey_light'], white]),
                ('GRID', (0, 0), (-1, -1), 0.5, UNIGOM_COLORS['grey_medium']),
                ('LINEBELOW', (0, 0), (-1, 0), 1, UNIGOM_COLORS['danger']),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            story.append(abs_table)
            story.append(Spacer(1, 1.2*cm))
        
        # Section 3: Retards (tableau optimisé)
        retards = report_data.get('retards', [])
        if retards:
            story.append(Paragraph("RETARDS DU JOUR", self.styles['UNIGOMSection']))
            
            ret_data = [['ID', 'Employé', 'Département', 'Date', 'Heure Arrivée', 'Device']]
            for ret_record in retards[:30]:
                ret_data.append([
                    str(ret_record.get('id', 'N/A')),
                    ret_record.get('employee_name', 'N/A')[:25] + '...' if len(ret_record.get('employee_name', '')) > 25 else ret_record.get('employee_name', 'N/A'),
                    ret_record.get('employee_department', 'N/A')[:18] + '...' if len(ret_record.get('employee_department', '')) > 18 else ret_record.get('employee_department', 'N/A'),
                    ret_record.get('retard_date', 'N/A'),
                    ret_record.get('time_in', 'N/A'),
                    ret_record.get('device_id', 'N/A')[:12] + '...' if len(ret_record.get('device_id', '')) > 12 else ret_record.get('device_id', 'N/A')
                ])
            
            ret_table = Table(ret_data, colWidths=[1.2*cm, 4.5*cm, 2.8*cm, 2.8*cm, 2.2*cm, 2.3*cm])
            ret_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), UNIGOM_COLORS['warning']),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (1, 1), (1, -1), 'LEFT'),
                ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [UNIGOM_COLORS['grey_light'], white]),
                ('GRID', (0, 0), (-1, -1), 0.5, UNIGOM_COLORS['grey_medium']),
                ('LINEBELOW', (0, 0), (-1, 0), 1, UNIGOM_COLORS['warning']),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            story.append(ret_table)
            story.append(Spacer(1, 1.2*cm))
        
        # Section 4: Employés sans pointage (tableau optimisé)
        no_attendance = report_data.get('employees_without_attendance', [])
        if no_attendance:
            story.append(Paragraph("EMPLOYÉS SANS POINTAGE", self.styles['UNIGOMSection']))
            
            no_data = [['ID', 'Employé', 'Département', 'ID Biométrique', 'Statut', 'Notes']]
            for no_record in no_attendance[:30]:
                no_data.append([
                    str(no_record.get('id', 'N/A')),
                    no_record.get('employee_name', 'N/A')[:25] + '...' if len(no_record.get('employee_name', '')) > 25 else no_record.get('employee_name', 'N/A'),
                    no_record.get('employee_department', 'N/A')[:18] + '...' if len(no_record.get('employee_department', '')) > 18 else no_record.get('employee_department', 'N/A'),
                    no_record.get('employee_biometric_id', 'N/A'),
                    'Aucun pointage',
                    no_record.get('notes', 'N/A')[:50] + '...' if len(no_record.get('notes', '')) > 50 else no_record.get('notes', 'N/A')
                ])
            
            no_table = Table(no_data, colWidths=[1.2*cm, 4.2*cm, 2.6*cm, 2.8*cm, 2.0*cm, 4.5*cm])
            no_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), UNIGOM_COLORS['grey_dark']),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (1, 1), (1, -1), 'LEFT'),
                ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [UNIGOM_COLORS['grey_light'], white]),
                ('GRID', (0, 0), (-1, -1), 0.5, UNIGOM_COLORS['grey_medium']),
                ('LINEBELOW', (0, 0), (-1, 0), 1, UNIGOM_COLORS['grey_dark']),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            story.append(no_table)
            story.append(Spacer(1, 1.2*cm))
        
        # Pied de page professionnel
        story.append(Spacer(1, 1*cm))
        story.append(Paragraph("Rapport généré par le système UNIGOM Biométrie", self.styles['UNIGOMFooter']))
        story.append(Paragraph("Document confidentiel - Usage interne uniquement", self.styles['UNIGOMFooter']))
        
        # Construction du PDF avec en-tête/pied personnalisés
        def on_first_page(canvas_obj, doc):
            self.create_header_footer_landscape(canvas_obj, doc)
        
        def on_later_pages(canvas_obj, doc):
            self.create_header_footer_landscape(canvas_obj, doc)
        
        doc.build(story, onFirstPage=on_first_page, onLaterPages=on_later_pages)
        
        # Récupération du PDF
        buffer.seek(0)
        pdf_data = buffer.getvalue()
        buffer.close()
        
        return pdf_data
    
    def _calculate_percentage(self, value: int, total: int) -> str:
        """Calcule le pourcentage"""
        if total == 0:
            return "0"
        return f"{round((value / total) * 100, 1)}"
    
    def _get_status_badge(self, status: str) -> str:
        """Retourne le statut avec formatage"""
        status_map = {
            'present': '✓ Présent',
            'absent': '✗ Absent', 
            'late': '⚠ Retard',
            'incomplete': '◐ Incomplet'
        }
        return status_map.get(status.lower(), status)

# Instance globale
pdf_generator = UNIGOMPDFGenerator()
