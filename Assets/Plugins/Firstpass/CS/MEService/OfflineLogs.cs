using System.Collections.Generic;
using UnityEngine;
namespace MEService
{
	public class OfflineLogs
	{
		public class Item
		{
			public string key = string.Empty;

			public uint slotId;

			public double deltaValue;

			public string type = string.Empty;

			public double currentValue;

			public int itemNumber;

			public string itemHash = string.Empty;

			public Item(string key, uint slotId, double deltaValue, string type, double currentValue, int itemNumber, string itemHash)
			{
				this.key = key;
				this.slotId = slotId;
				this.deltaValue = deltaValue;
				this.type = type;
				this.currentValue = currentValue;
				this.itemNumber = itemNumber;
				this.itemHash = itemHash;
			}

			public override string ToString()
			{
				return slotId.ToString() + deltaValue + type.ToString() + currentValue + itemNumber + itemHash;
			}
		}

		private Dictionary<string, Item> items = new Dictionary<string, Item>();

		public void Add(string key, uint slotId, double deltaValue, string type, double currentValue, int itemNumber, string itemHash)
		{
			Item value = new Item(key, slotId, deltaValue, type, currentValue, itemNumber, itemHash);
			string slotKey = Misc.GetSlotKey(slotId, key, itemNumber);
			if (!items.ContainsKey(slotKey))
			{
				items.Add(slotKey, value);
			}
			else
			{
				items[slotKey] = value;
			}
		}

		public void Clear()
		{
			items.Clear();
			PlayerPrefs.SetInt("MEService.event.listlog", 0);
			PlayerPrefs.SetString("MEService.event.listlog.hash", Misc.GenerateHash("0"));
		}

		public Dictionary<string, Item> GetItems()
		{
			return items;
		}

		public override string ToString()
		{
			string text = string.Empty;
			foreach (KeyValuePair<string, Item> item in items)
			{
				text += item.Value.ToString();
			}
			return text;
		}
	}
}
