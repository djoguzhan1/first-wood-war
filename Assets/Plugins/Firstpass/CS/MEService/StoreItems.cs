namespace MEService
{
	public static class StoreItems
	{
		public static StoreItem[] items;

		public static string[] ToStringArray()
		{
			string[] array = new string[items.Length];
			int num = 0;
			StoreItem[] array2 = items;
			foreach (StoreItem storeItem in array2)
			{
				array[num] = storeItem.id;
				num++;
			}
			return array;
		}
	}
}
