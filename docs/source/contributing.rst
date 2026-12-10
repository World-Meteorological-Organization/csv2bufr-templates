Contributing
============

Contributions of new templates, fixes and sample data are welcome via pull
requests to the
`GitHub repository <https://github.com/World-Meteorological-Organization/csv2bufr-templates>`_.

To report a correction, error or omission in a template, sample file or this
documentation, please
`raise an issue <https://github.com/World-Meteorological-Organization/csv2bufr-templates/issues>`_
on GitHub. Include the template name and version, and, where possible, the
input data and the BUFR message or error produced.

When adding a new template, please:

#. Add the template JSON to ``templates/``, conforming to
   ``csv2bufr-template-v2.json`` or ``csv2bufr-template-v4.json``, with a
   complete ``metadata`` block. Use v4 if the template needs features only
   available in that version, such as ``pack_subsets`` to encode multiple
   CSV rows as subsets of a single BUFR message.
#. Add an example CSV file to ``samples/``.
#. Add a page for the template under ``docs/source/templates/`` and list it in
   ``docs/source/templates/index.rst``.
#. Add the template to the contents list in ``README.md``.

Versions and provenance
-----------------------

Every change to a template that is published must be traceable, so that a
BUFR message, or an error found in one, can be linked back to the exact
mapping used to produce it. The ``metadata`` block of each template records
this. In a v4 template it contains:

``label`` and ``description`` (required)
   A short name for the template and a sentence on what it encodes.

``version`` (required)
   The template version. Increase it for every published change.

``id`` (required)
   A UUID that identifies this template **at this version**. Generate a new
   UUID (version 4) whenever the version changes; never reuse an ``id``.

``dateReleased``
   The date this version of the template was released, as ``YYYY-MM-DD``.

``author`` and ``editor``
   The person who created the template and the person who made the current
   version, given as GitHub handles, for example ``@david-i-berry``.

``references``
   The documents the template has been checked against, for example the
   relevant regulations in the *Manual on Codes* (WMO-No. 306) and the
   edition used. The BUFR master table version is given separately in the
   template's ``masterTablesVersionNumber``.

``deprecates`` and ``deprecatedBy``
   The ``id`` values of the templates that this template replaces, or that
   replace it. Use these when a new template takes over from an existing one,
   for example after a change of BUFR sequence.

For example:

.. code-block:: json

   {
       "metadata": {
           "label": "DAYCLI",
           "description": "Sequence for version 3 of the DAYCLI data format.",
           "version": "1",
           "author": "@david-i-berry",
           "editor": "@alhelguera",
           "dateReleased": "2026-10-16",
           "id": "ba02512f-c312-4778-aed0-b18c30d12f4e",
           "deprecates": ["2fe51aa5-d98a-4712-9954-45c7075462da"],
           "references": [
               {
                   "title": "Manual on Codes (WMO-No. 306), Volume I.2",
                   "section": "BUFR Table D - 3 07 095"
               }
           ]
       }
   }

v2 templates record the date of the current version in ``dateModified``
instead of ``dateReleased``, and may include a ``history`` list with one entry
per version, oldest first, each with ``version``, ``id``, ``date``,
``editor`` and ``changes``. The last entry must match the current ``version``
and ``id``. v4 templates have no ``history``.

Update the version shown on the template's documentation page at the same
time.

Building the documentation locally
----------------------------------

.. code-block:: bash

   pip install -r docs/requirements.txt
   cd docs
   make html

The generated HTML is written to ``docs/_build/html``.
