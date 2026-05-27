from datetime import datetime
from pathlib import Path
from django.conf import settings


def generate_receipt(order):
    lines = []
    lines.append("=" * 50)
    lines.append("          DELIDETALLES - COMPROBANTE DE PEDIDO")
    lines.append("=" * 50)
    lines.append("")
    lines.append(f"Pedido N°: {order.id}")
    lines.append(f"Fecha: {order.created_at.strftime('%d/%m/%Y %H:%M')}")
    lines.append(f"Cliente: {order.user.name}")
    lines.append(f"Email: {order.user.email}")
    lines.append(f"Teléfono: {order.user.phone or 'No registrado'}")
    lines.append("")
    lines.append("-" * 50)
    lines.append("PRODUCTOS:")
    lines.append("-" * 50)
    for item in order.items.all():
        lines.append(f"  {item.quantity}x {item.product_name}")
        lines.append(f"     ${item.unit_price:.0f} c/u  ->  ${item.subtotal():.0f}")
    lines.append("")
    lines.append("-" * 50)
    lines.append(f"TOTAL: ${order.total:.0f}")
    lines.append("-" * 50)
    lines.append("")
    lines.append("DATOS DE ENTREGA:")
    lines.append(f"  Dirección: {order.address}")
    lines.append(f"  Fecha de entrega: {order.delivery_date.strftime('%d/%m/%Y')}")
    if order.notes:
        lines.append(f"  Notas: {order.notes}")
    lines.append("")
    lines.append(f"Estado actual: {order.get_status_display()}")
    lines.append("")
    lines.append("=" * 50)
    lines.append("      ¡Gracias por tu compra en Delidetalles!")
    lines.append("=" * 50)

    return "\n".join(lines)


def save_receipt_file(order):
    content = generate_receipt(order)
    receipt_dir = Path(settings.MEDIA_ROOT) / "receipts"
    receipt_dir.mkdir(parents=True, exist_ok=True)
    filepath = receipt_dir / f"pedido_{order.id}.txt"
    filepath.write_text(content, encoding="utf-8")
    return filepath


def whatsapp_message(order):
    items_text = []
    for item in order.items.all():
        items_text.append(f"  • {item.quantity}x {item.product_name} — ${item.subtotal():.0f}")

    items_str = "\n".join(items_text)
    number = getattr(settings, "WHATSAPP_NUMBER", "")
    admin_url = f"{settings.BASE_DIR}/admin/orders/order/{order.id}/change/"

    message = (
        f"🛒 *Nuevo Pedido #{order.id}*\n"
        f"👤 *Cliente:* {order.user.name}\n"
        f"📧 {order.user.email}\n"
        f"📱 {order.user.phone or 'No registrado'}\n\n"
        f"📦 *Productos:*\n{items_str}\n\n"
        f"💰 *Total:* ${order.total:.0f}\n\n"
        f"📍 *Dirección:* {order.address}\n"
        f"📅 *Entrega:* {order.delivery_date.strftime('%d/%m/%Y')}\n"
        f"📝 *Notas:* {order.notes or 'Sin notas'}\n\n"
        f"🔗 Panel admin: {admin_url}"
    )

    return message, number


def save_whatsapp_notification(order):
    msg, number = whatsapp_message(order)
    notif_dir = Path(settings.MEDIA_ROOT) / "notificaciones"
    notif_dir.mkdir(parents=True, exist_ok=True)
    filepath = notif_dir / f"whatsapp_pedido_{order.id}.txt"
    content = (
        f" Para: {number}\n"
        f"{'=' * 60}\n"
        f"{msg}\n"
        f"{'=' * 60}\n"
        f"Archivo adjunto: media/receipts/pedido_{order.id}.txt\n"
    )
    filepath.write_text(content, encoding="utf-8")
    return filepath, number
