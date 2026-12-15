import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from forx import convert


class ConversionOutputTest(unittest.TestCase):
    def output(self, currency, price, *flags):
        stream = io.StringIO()
        with patch("sys.argv", ["forx", "EUR", currency] + list(flags)), \
                patch.object(convert, "get_price", return_value=price), \
                redirect_stdout(stream):
            convert.main()
        return stream.getvalue().strip()

    def test_fiat_precision(self):
        for code, value, expected in [
            ("BHD", 1234.5678, "1,234.568"),
            ("JPY", 1234.6, "1,235"),
            ("USD", 0.5, "0.50"),
            ("USD", 0, "0.00"),
        ]:
            with self.subTest(code=code, value=value):
                symbol = convert.FIAT_CURRENCIES[code]["sympol"]
                self.assertEqual(self.output(code, value), symbol + expected)

    def test_crypto_keeps_precision(self):
        symbol = convert.CRYPTO_CURRENCIES["BTC"]["sympol"]
        self.assertEqual(self.output("BTC", 1.23456789), symbol + "1.23456789")

    def test_unformatted_output(self):
        self.assertEqual(self.output("JPY", 12.345, "-f"), "12.345")
