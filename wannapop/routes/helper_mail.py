import smtplib, ssl
from email.message import EmailMessage
from email.utils import formataddr
from flask import url_for

class MailManager:

    def init_app(self, app):
        # agafo els paràmetres de configuració
        self.sender_name = app.config.get('MAIL_SENDER_NAME')
        self.sender_addr = app.config.get('MAIL_SENDER_ADDR')
        self.sender_password = app.config.get('MAIL_SENDER_PASSWORD')
        self.smtp_server = app.config.get('MAIL_SMTP_SERVER')
        self.smtp_port = app.config.get('MAIL_SMTP_PORT')
        self.starttls = app.config.get('MAIL_STARTTLS')
        self.auth = app.config.get('MAIL_AUTH')
 
        # els missatges de contacte s'envien a aquesta adreça
        self.contact_addr = app.config.get('CONTACT_ADDR')

    def send_contact_msg(self, user, msg):

        subject = "Mensaje de contacto"
        content = f"""Mensaje de contacto recibido de {user.email}:
        {msg}

        Gracias!        
        """

        self.__send_mail(
            dst_name = "Receptor/a de contacto",
            dst_addr = self.contact_addr,
            subject = subject,
            content = content
        )

    def send_verify_msg(self, user):
        subject = "Bienvenid@ a Wannapop!"

        verify_url = url_for("auth_bp.verificar",user_id=user.id,email_token=user.email_token,_external=True)
        htmlMissatge = f"""\
        <html>
            <body>
                <p>Hola {user.name}!<br>
                Para verificar tu usuario y poder iniciar sesión, haz click en este enlace:</p>
                <a href="{verify_url}">VERIFICAR CUENTA</a>
                <p>Gracias!</p>
            </body>
        </html>
        """

        self.__send_mail(
            dst_name = user.name,
            dst_addr = user.email,
            subject = subject,
            content = htmlMissatge,
            subtype="html"
        )

    #envia notificació al venedor quan envien oferta als seus productes
    
    def send_oferta_recibida(self, product, offer):
        subject="Un producto tuyo ha recibido una oferta!"
        content=f"""Hola {product.seller.name},

{offer.buyer.name} ha hecho una oferta de {offer.offer} € por tu producto "{product.title}".

Entra en Wannapop y ve a Ventas > Pendientes para aceptarla.

El equipo de Wannapop"""

        self.__send_mail(
            dst_addr=product.seller.email,
            dst_name=product.seller.name, 
            subject=subject,
            content=content
        )

    def send_oferta_aceptada(self, offer):
        subject="La oferta que te habían aceptado ha sido revocada"
        content=f"""Hola {offer.buyer.name},
        
Han aceptado tu oferta {offer.offer} € por el producto {offer.product.title}.

Instrucciones del vendedor:
{offer.accepted_offer.instructions}

Puedes consultarlas también en Wannapop, en Compras > Aceptadas.

El equipo de Wannapop"""
        
        self.__send_mail(
            dst_addr=offer.buyer.email,
            dst_name=offer.buyer.name,
            subject=subject,
            content=content
        )

    def send_oferta_cancelada(self, offer):
        subject="Tu oferta ha sido cancelada"
        content=f"""Hola {offer.buyer.name},
        
El vendedor ha anulado la aceptación de tu oferta {offer.offer} € por el producto {offer.product.title}.

Tu oferta vuelve a estar pendiente.
        
El equipo de Wannapop"""

        self.__send_mail(
            dst_addr=offer.buyer.email,
            dst_name=offer.buyer.name,
            subject=subject,
            content=content
            )

    def send_producto_vendido(self, offer):
        subject="El producto que habías ofertado se ha vendido"
        content=f"""Hola {offer.buyer.name},
        
El producto {offer.product.title} al que hiciste la oferta por {offer.offer} € se ha vendido.

El equipo de Wannapop"""

        self.__send_mail(
            dst_addr=offer.buyer.email,
            dst_name=offer.buyer.name,
            subject=subject,
            content=content
            )

    def send_oferta_actualizada(self, offer):
        subject="Una oferta de tu producto ha sido actualizada"
        content=f"""Hola {offer.product.seller.name},
        
{offer.buyer.name} ha actualizado la oferta del producto {offer.product.title} a {offer.offer} €.

El equipo de Wannapop"""

        self.__send_mail(
            dst_addr=offer.product.seller.email,
            dst_name=offer.product.seller.name,
            subject=subject,
            content=content
            )


    # https://realpython.com/python-send-email/#option-2-using-starttls
    def __send_mail(self, dst_name, dst_addr, subject, content, subtype="plain"):
        context = ssl.create_default_context()
        with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
            server.ehlo()  # Can be omitted

            if self.starttls:
                server.starttls(context=context)
                server.ehlo()

            if self.auth:
                server.login(self.sender_addr, self.sender_password)

            msg = EmailMessage()
            msg['From'] = formataddr((self.sender_name, self.sender_addr))
            msg['To'] = formataddr((dst_name, dst_addr))
            msg['Subject'] = subject
            msg.set_content(content, subtype=subtype)

            server.send_message(msg, from_addr=self.sender_addr, to_addrs=dst_addr)

    