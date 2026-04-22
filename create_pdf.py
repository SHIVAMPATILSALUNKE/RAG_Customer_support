# create_pdf.py
# This script converts our text content into a proper PDF file
# Run this ONCE to create your knowledge base PDF

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.colors import HexColor
import os

def create_customer_support_pdf():
    """
    Creates a professional-looking PDF knowledge base
    for the customer support RAG system.
    """
    
    # Output file path
    output_path = os.path.join("documents", "customer_support_knowledge_base.pdf")
    
    print("=" * 60)
    print("📄 Creating Customer Support Knowledge Base PDF")
    print("=" * 60)
    
    # Create the PDF document
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    # Get default styles
    styles = getSampleStyleSheet()
    
    # Create custom styles
    # Title style - Big and bold
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=20,
        spaceBefore=10,
        textColor=HexColor('#1a237e'),  # Dark blue
        fontName='Helvetica-Bold'
    )
    
    # Section heading style
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=10,
        spaceBefore=20,
        textColor=HexColor('#0d47a1'),  # Blue
        fontName='Helvetica-Bold'
    )
    
    # Normal text style
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=6,
        spaceBefore=2,
        fontName='Helvetica',
        leading=16  # Line spacing
    )
    
    # Company name style
    company_style = ParagraphStyle(
        'CompanyStyle',
        parent=styles['Normal'],
        fontSize=13,
        spaceAfter=5,
        textColor=HexColor('#455a64'),
        fontName='Helvetica-Oblique'
    )
    
    # ============================================================
    # CONTENT OF THE PDF
    # Add all your knowledge base content here
    # ============================================================
    
    content_data = [
        # Format: ("type", "text")
        # type = "title", "heading", "text", "space"
        
        ("title", "TechHelper Solutions"),
        ("company", "Customer Support Knowledge Base - Official Documentation"),
        ("space", ""),
        
        # ---- REFUND POLICY ----
        ("heading", "1. REFUND POLICY"),
        ("text", "We offer a 30-day money-back guarantee on all products purchased from TechHelper Solutions."),
        ("text", "To request a refund, please contact our support team at support@techhelper.com with your order number and reason for the refund."),
        ("text", "Refunds are processed within 5-7 business days after approval."),
        ("text", "Digital products and downloadable software are non-refundable once they have been downloaded or activated."),
        ("text", "Partial refunds may be issued for products that have been partially used within the 30-day period."),
        ("text", "Refund requests made after 30 days will be evaluated on a case-by-case basis."),
        ("space", ""),
        
        # ---- SHIPPING INFORMATION ----
        ("heading", "2. SHIPPING INFORMATION"),
        ("text", "Standard shipping takes 5-7 business days within the United States."),
        ("text", "Express shipping is available and takes 2-3 business days for an additional fee."),
        ("text", "Free standard shipping is offered on all orders over $50."),
        ("text", "International shipping is available to over 50 countries worldwide."),
        ("text", "International orders typically take 10-15 business days to arrive."),
        ("text", "You will receive a tracking number via email once your order has been shipped."),
        ("text", "Use your tracking number on our website or the carrier website to track your package."),
        ("text", "We are not responsible for delays caused by customs or international regulations."),
        ("space", ""),
        
        # ---- TECHNICAL SUPPORT ----
        ("heading", "3. TECHNICAL SUPPORT"),
        ("text", "For technical issues with any of our products, first try restarting your device as this resolves 60% of common issues."),
        ("text", "Check our online FAQ and troubleshooting guide at support.techhelper.com before contacting support."),
        ("text", "Our technical support team is available Monday to Friday from 9 AM to 6 PM Eastern Standard Time (EST)."),
        ("text", "Premium members have access to 24/7 emergency technical support through our priority hotline."),
        ("text", "For software issues, ensure you have the latest version installed by checking our downloads page."),
        ("text", "Screen sharing support sessions are available for complex technical issues by appointment."),
        ("text", "Community support forums are available 24/7 where you can find solutions from other users."),
        ("space", ""),
        
        # ---- ACCOUNT MANAGEMENT ----
        ("heading", "4. ACCOUNT MANAGEMENT"),
        ("text", "To reset your password, click the Forgot Password link on the login page and follow the instructions."),
        ("text", "A password reset link will be sent to your registered email address within 5 minutes."),
        ("text", "Your account will be locked after 5 consecutive failed login attempts for security purposes."),
        ("text", "To unlock your account, contact our support team with a valid government-issued ID for verification."),
        ("text", "Email verification is required when creating a new account or changing your email address."),
        ("text", "You can update your account information including name, address, and payment methods in Account Settings."),
        ("text", "Two-factor authentication (2FA) is available and highly recommended for account security."),
        ("space", ""),
        
        # ---- PRODUCT WARRANTY ----
        ("heading", "5. PRODUCT WARRANTY"),
        ("text", "All hardware products purchased from TechHelper Solutions come with a standard 1-year manufacturer warranty."),
        ("text", "The warranty covers manufacturing defects and hardware failures under normal usage conditions."),
        ("text", "Physical damage, water damage, and damage caused by misuse are NOT covered under the standard warranty."),
        ("text", "Extended warranty plans are available for purchase within 30 days of product purchase."),
        ("text", "Extended warranty extends coverage to 2 or 3 years depending on the plan chosen."),
        ("text", "To make a warranty claim, contact support with your proof of purchase and product serial number."),
        ("text", "Warranty claims are evaluated within 3-5 business days of receiving the product."),
        ("space", ""),
        
        # ---- PAYMENT METHODS ----
        ("heading", "6. PAYMENT METHODS"),
        ("text", "We accept all major credit cards including Visa, MasterCard, American Express, and Discover."),
        ("text", "PayPal payments are accepted for both one-time purchases and subscription services."),
        ("text", "Bank transfer (ACH) is available for orders over $500 for business customers."),
        ("text", "Cryptocurrency payments including Bitcoin and Ethereum are coming in our next platform update."),
        ("text", "All payment transactions are secured with 256-bit SSL encryption for your protection."),
        ("text", "We do not store complete credit card information on our servers - only the last 4 digits."),
        ("text", "Purchase orders (PO) are accepted for verified business and enterprise accounts."),
        ("space", ""),
        
        # ---- CANCELLATION POLICY ----
        ("heading", "7. CANCELLATION POLICY"),
        ("text", "Subscriptions can be cancelled at any time through your Account Settings page."),
        ("text", "There are absolutely no cancellation fees or penalties for cancelling your subscription."),
        ("text", "After cancellation, you will continue to have access to your subscription until the end of the current billing period."),
        ("text", "You can export all your data before cancellation using the Data Export feature in Settings."),
        ("text", "Reactivating a cancelled subscription restores all your previous data and settings."),
        ("text", "Annual subscription cancellations may be eligible for a prorated refund within 30 days."),
        ("space", ""),
        
        # ---- CONTACT INFORMATION ----
        ("heading", "8. CONTACT INFORMATION"),
        ("text", "General Support Email: support@techhelper.com"),
        ("text", "Technical Support Email: tech@techhelper.com"),
        ("text", "Billing Inquiries: billing@techhelper.com"),
        ("text", "Business Sales: sales@techhelper.com"),
        ("text", "Support Phone: 1-800-TECHHELP (1-800-832-4435)"),
        ("text", "Support Hours: Monday - Friday, 9 AM to 6 PM EST"),
        ("text", "Mailing Address: TechHelper Solutions, 123 Tech Street, New York, NY 10001"),
        ("space", ""),
        
        # ---- FAQ ----
        ("heading", "9. FREQUENTLY ASKED QUESTIONS"),
        ("text", "Q: How long does it take to process my order?"),
        ("text", "A: Orders are typically processed within 1-2 business days. You will receive a confirmation email with tracking details."),
        ("space", ""),
        ("text", "Q: Can I change my order after it has been placed?"),
        ("text", "A: Orders can be modified within 2 hours of placement. After that, the order enters processing and cannot be changed."),
        ("space", ""),
        ("text", "Q: Do you offer student or military discounts?"),
        ("text", "A: Yes! We offer 15% discount for verified students and 20% discount for active military and veterans."),
        ("space", ""),
        ("text", "Q: How do I track my refund status?"),
        ("text", "A: Log into your account and go to Order History. Refund status will be shown next to the relevant order."),
        ("space", ""),
        ("text", "Q: Is my personal data safe with TechHelper?"),
        ("text", "A: Yes. We follow GDPR and CCPA regulations. Your data is encrypted and never sold to third parties."),
    ]
    
    # ============================================================
    # BUILD THE PDF
    # ============================================================
    
    story = []  # This list holds all the PDF elements
    
    for item_type, item_text in content_data:
        
        if item_type == "title":
            story.append(Paragraph(item_text, title_style))
        
        elif item_type == "company":
            story.append(Paragraph(item_text, company_style))
        
        elif item_type == "heading":
            story.append(Paragraph(item_text, heading_style))
        
        elif item_type == "text":
            story.append(Paragraph(item_text, normal_style))
        
        elif item_type == "space":
            story.append(Spacer(1, 0.1 * inch))
    
    # Generate the PDF
    print("⏳ Generating PDF...")
    doc.build(story)
    
    # Check if file was created
    if os.path.exists(output_path):
        file_size = os.path.getsize(output_path)
        print(f"\n✅ PDF created successfully!")
        print(f"   📁 Location: {output_path}")
        print(f"   📊 File size: {file_size / 1024:.1f} KB")
        print(f"   📝 Sections: 9 knowledge base sections")
    else:
        print("❌ Error: PDF was not created!")


# Run the function
if __name__ == "__main__":
    
    # Make sure documents folder exists
    if not os.path.exists("documents"):
        os.makedirs("documents")
        print("📁 Created 'documents' folder")
    
    # Create the PDF
    create_customer_support_pdf()
    
    print("\n" + "=" * 60)
    print("✅ DONE! Your PDF is ready.")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Check the 'documents' folder")
    print("2. Open the PDF to verify content")
    print("3. Run: python app.py")
    print()