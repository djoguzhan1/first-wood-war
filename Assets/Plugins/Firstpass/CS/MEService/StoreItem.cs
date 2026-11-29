using System.Collections;
namespace MEService
{
	public class StoreItem
	{
		public string id = string.Empty;

		public string title = string.Empty;

		public string description = string.Empty;

		public string cost = string.Empty;

		public StoreItem(IDictionary json)
		{
			if (json != null)
			{
				id = (string)json["id"];
			}
		}
	}
}
