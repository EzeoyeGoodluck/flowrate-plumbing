"""FAQ page content. Answers may use {link:services-slug:text} and {page:path:text} placeholders."""

FAQ_GROUPS = [
    ('Booking &amp; coverage', [
        ('Which areas do you cover?', 'We&#39;re based in Telford and cover around 20 miles, including Wellington, Shifnal, Bridgnorth, Much Wenlock and Shrewsbury. See {page:areas/:all areas we cover}.'),
        ('What are your opening hours?', 'Monday to Friday, 9am to 5pm. You can send a WhatsApp message at any time and we&#39;ll reply during working hours.'),
        ('How do I book?', 'Call <a href="tel:+447982303749">07982 303749</a> or send a WhatsApp message. A photo of the problem helps us give you a quicker answer.'),
        ('Will I know the price before you start?', 'Yes. We look at the job and agree a price with you before any work starts. We won&#39;t do extra work without your go-ahead.'),
        ('Do you take on small jobs?', 'Yes. Dripping taps, running toilets and other small jobs are all welcome. See {link:general-plumbing:general plumbing}.'),
    ]),
    ('Gas safety', [
        ('Are you Gas Safe registered?', 'Yes. All our gas work is carried out by a Gas Safe registered engineer. You can check any engineer on the <a href="https://www.gassaferegister.co.uk" target="_blank" rel="noopener">Gas Safe Register</a>.'),
        ('Are you insured?', 'Yes. We have £1 million public liability insurance.'),
        ('What should I do if I smell gas?', 'Leave the property, don&#39;t use light switches or anything electrical, turn off the gas at the meter if you can, and call the National Gas Emergency Service on <a href="tel:08001119999">0800 111 999</a>.'),
        ('Should I have a carbon monoxide alarm?', 'Yes. Fit one in any room with a gas appliance, and have your gas appliances checked every year.'),
    ]),
    ('Boilers &amp; heating', [
        ('How often should my boiler be serviced?', 'Once every 12 months. It keeps the boiler safe and efficient, and most manufacturers need it to keep the warranty valid. See {link:boiler-servicing:boiler servicing}.'),
        ('My boiler pressure keeps dropping. What should I do?', 'Most boilers need around 1 to 1.5 bar when the heating is cold. If you keep having to top it up, there&#39;s likely a leak or a faulty part that needs finding. See {link:boiler-repairs:boiler repairs}.'),
        ('Should I repair or replace my boiler?', 'It depends on the age of the boiler, the fault and whether parts are still available. We&#39;ll give you an honest view of both options. See {link:boiler-installation:boiler installation}.'),
        ('Why are my radiators cold at the bottom?', 'Usually a build-up of sludge in the system. A power flush can clear it. See {link:central-heating:central heating}.'),
        ('Can you fit a smart thermostat?', 'Yes. We fit and set up smart controls such as Tado.'),
    ]),
    ('Landlords', [
        ('How often do landlords need a gas safety check?', 'Every 12 months. Tenants need a copy of the record within 28 days of the check, and landlords must keep each record for at least 2 years. See {link:landlord-gas-safety-certificates:landlord gas safety certificates}.'),
        ('Can you service the boiler on the same visit?', 'Yes. Doing both together saves arranging access twice.'),
    ]),
    ('Plumbing', [
        ('What should I do if a pipe bursts?', 'Turn off the water at the stopcock, usually under the kitchen sink. If it&#39;s safe, switch off electrics near the water, open the cold taps to drain the system, then call us. See {link:leak-repairs:leak repairs}.'),
        ('Can you find a leak I can&#39;t see?', 'Yes. We can track down hidden leaks behind walls and under floors, then fix them.'),
        ('Do you do bathroom plumbing?', 'Yes, from moving pipework for a new layout to fitting and connecting the new suite. See {link:bathroom-renovations:bathroom renovations}.'),
    ]),
]
