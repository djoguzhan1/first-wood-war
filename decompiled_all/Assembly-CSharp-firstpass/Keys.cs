public static class Keys
{
	private static string[] guiKeys = new string[15]
	{
		"fww.shop.bottle20", "fww.shop.bottle50", "fww.shop.bottle120", "fww.shop.bottle300", "fww.shop.bottle1000", "fww.shop.exp1000", "fww.shop.exp1500", "fww.shop.exp3000", "fww.shop.exp5000", "fww.shop.exp10000",
		"fww.shop.bottle20.sale", "fww.shop.bottle50.sale", "fww.shop.bottle120.sale", "fww.shop.bottle300.sale", "fww.shop.bottle1000.sale"
	};

	private static string[] shopIds = new string[15]
	{
		"fww.ww.shop.bottle20", "fww.ww.shop.bottle50", "fww.ww.shop.bottle120", "fww.ww.shop.bottle300", "fww.ww.shop.bottle1000", "fww.ww.shop.exp1000", "fww.ww.shop.exp1500", "fww.ww.shop.exp3000", "fww.ww.shop.exp5000", "fww.ww.shop.exp10000",
		"fww.ww.shop.bottle20.sale", "fww.ww.shop.bottle50.sale", "fww.ww.shop.bottle120.sale", "fww.ww.shop.bottle300.sale", "fww.ww.shop.bottle1000.sale"
	};

	public static int appId => 0;

	public static string appVersion => "1.9";

	public static uint appMultiplayerVersion => 5u;

	public static string serverUpdateUrl => "http://firstwoodwar.com/update";

	public static string serverSystemUrl => "http://firstwoodwar.com/system";

	public static string serverBulletsController => "/androidww/bullets.php";

	public static string serverOffersController => "/androidww/offers.php";

	public static string serverSalesController => "/androidww/sale.php";

	public static string serverDateController => "/date.php";

	public static string[] shopKeys => shopIds;

	public static string flurryKey => "7VQ8X5DMMMQYVVFKJX8N";

	public static string googlePlayKey => "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAgvi52zBcxsmL8ZEbWR+28wRAYlE5M++glM3XLtwaEDyTYypwwZ22VjGbUuEWKZIS+Z/lYXUl6hDLR1XBhmW2h3kLxkMqY+4ooExku9qZmQbS8rOTIw2hZs4u63KArziwXV7OQ6gRffyUu6fJx/dlDmaJ87Fv7WgEjjY7bqlSRhjUggzY6HvarYD1VR6NUcYDoRUEWeoKZ4l/8XQlq9M05bj1LjmsBC3gFBGjx5ip6HZcGglySNRZ9RRN0bEhgjEdKuLSCiEVXunol4zlYTCNP0N0kQ2HL0tbuV70313hYtJxQCurt0A9KAYLbjM4vpBTsREzufhmfr2ylXc6qQoVGwIDAQAB";

	public static string tapJoyId => "accc280c-d894-4451-8248-f1626f876749";

	public static string tapJoyKey => "fgB4Ae8ev6Im4VtjBIbo";

	public static string tapJoyURL { get; set; }

	public static string appTrackingId => "100";

	public static string appTrackingKey => "34997c008659fdfc70c4df7a8e4f00fe";

	public static string getShopKey(string defaultKey)
	{
		for (int i = 0; i < shopIds.Length; i++)
		{
			if (shopIds[i] == defaultKey)
			{
				return guiKeys[i];
			}
		}
		return defaultKey;
	}

	public static string getShopItem(int value, string type)
	{
		return "fww.ww.shop." + type + value;
	}
}
