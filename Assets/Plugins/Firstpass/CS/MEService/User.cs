using System.Collections;
using System.Collections.Generic;
using UnityEngine;
namespace MEService
{
	public class User
	{
		public struct Slot
		{
			public readonly uint id;

			public readonly string name;

			public static Slot Empty;

			public Slot(uint id, string name)
			{
				this.id = id;
				this.name = name;
			}
		}

		public class Slots
		{
			private Dictionary<int, Slot> slots;

			public int count => slots.Count;

			public Slots()
			{
				slots = new Dictionary<int, Slot>();
			}

			public void Setup(IList props)
			{
				if (props == null)
				{
					return;
				}
				int num = 0;
				string empty = string.Empty;
				clear();
				foreach (IDictionary prop in props)
				{
					empty = prop["slot_name"].ToString();
					addSlotRaw(num, empty);
					num++;
				}
			}

			private void clear()
			{
				int num = PlayerPrefs.GetInt("MEService.slots.count", 0);
				for (int i = 0; i < num; i++)
				{
					PlayerPrefs.DeleteKey("MEService.slots." + i + ".id");
					PlayerPrefs.DeleteKey("MEService.slots." + i + ".name");
				}
				PlayerPrefs.SetInt("MEService.slots.count", 0);
				slots.Clear();
			}

			private Slot addSlotRaw(int id, string value)
			{
				Slot slot = new Slot((uint)id, value);
				if (slots.ContainsKey(id))
				{
					slots[id] = slot;
				}
				else
				{
					slots.Add(id, slot);
					int num = PlayerPrefs.GetInt("MEService.slots.count", 0) + 1;
					PlayerPrefs.SetInt("MEService.slots.count", num);
					PlayerPrefs.SetInt("MEService.slots." + num + ".id", id);
					PlayerPrefs.SetString("MEService.slots." + num + ".name", value);
				}
				return slot;
			}

			public Dictionary<int, Slot> getSlots()
			{
				if (slots.Count == 0)
				{
					slots.Clear();
					int num = PlayerPrefs.GetInt("MEService.slots.count", 0);
					for (int i = 0; i < num; i++)
					{
						int id = PlayerPrefs.GetInt("MEService.slots." + i + ".id", 0);
						string value = PlayerPrefs.GetString("MEService.slots." + i + ".name", string.Empty);
						addSlotRaw(id, value);
					}
				}
				return slots;
			}

			public int getSlotNumber(Slot slot)
			{
				int num = 0;
				foreach (KeyValuePair<int, Slot> slot2 in slots)
				{
					if (slot2.Key == slot.id)
					{
						return num;
					}
					num++;
				}
				return 0;
			}

			public void switchTo(Slot slot)
			{
				Service.user.slotId = slot.id;
			}

			public void createNew(Slot slot)
			{
				addSlotRaw((int)slot.id, slot.name);
			}

			public Slot createNew()
			{
				int num = count;
				if (count == 1 && slots[0].id == 0 && slots[0].name == "default")
				{
					slots.Clear();
					num = 0;
				}
				return addSlotRaw(num, "Auto" + num);
			}
		}

		public struct Property
		{
			public readonly uint slotId;

			public readonly string key;

			public readonly double value;

			public Property(uint slotId, string key, double value)
			{
				this.slotId = slotId;
				this.key = key;
				this.value = value;
			}
		}

		public class Properties
		{
			private Dictionary<string, Property> list;

			public Properties()
			{
				list = new Dictionary<string, Property>();
			}

			public void Setup(IList props)
			{
				if (props == null)
				{
					return;
				}
				string empty = string.Empty;
				uint num = 0u;
				double num2 = 0.0;
				clear();
				foreach (IDictionary prop in props)
				{
					num = uint.Parse(prop["pp_slotid"].ToString());
					empty = (string)prop["pp_name"];
					num2 = double.Parse(prop["pp_value"].ToString());
					Debug.LogError(empty + " :: " + num2);
					setRawValue(num, empty, num2);
				}
			}

			private void clear()
			{
				foreach (KeyValuePair<string, Property> item in list)
				{
					PlayerPrefs.DeleteKey("MEService.list." + item.Key);
				}
				list.Clear();
			}

			public void subValue(string key, object value)
			{
				Service.SubValue(Service.user.slotId, key, double.Parse(value.ToString()));
			}

			public void addValue(string key, object value)
			{
				Service.AddValue(Service.user.slotId, key, double.Parse(value.ToString()));
			}

			public void setValue(string key, object value)
			{
				Service.SetValue(Service.user.slotId, key, double.Parse(value.ToString()));
			}

			public double getValue(string key)
			{
				return getValue(Service.user.slotId, key);
			}

			public double getValue(uint slotId, string key)
			{
				string slotKey = Misc.GetSlotKey(slotId, key);
				bool flag = list.ContainsKey(slotKey);
				if (!flag)
				{
					setRawValue(slotId, key, PlayerPrefs.GetFloat("MEService.list." + slotKey, 0f));
					flag = true;
				}
				if (flag)
				{
					return list[slotKey].value;
				}
				return 0.0;
			}

			public void setRawValue(uint slotId, string key, double value)
			{
				Property value2 = new Property(slotId, key, value);
				string slotKey = Misc.GetSlotKey(slotId, key);
				if (list.ContainsKey(slotKey))
				{
					list[slotKey] = value2;
				}
				else
				{
					list.Add(slotKey, value2);
				}
				PlayerPrefs.SetFloat("MEService.list." + slotKey, (float)value);
			}

			public double calcValue(uint slotId, string key, string type, double delta)
			{
				double num = getValue(slotId, key);
				switch (type)
				{
				case "add":
					num += delta;
					break;
				case "subtract":
					num -= delta;
					break;
				case "set":
					num = delta;
					break;
				}
				setRawValue(slotId, key, num);
				return num;
			}

			public Dictionary<string, Property> getList()
			{
				return list;
			}
		}

		public struct Score
		{
			public readonly uint id;

			public readonly string name;

			public readonly uint value;

			public readonly uint number;

			public Score(IDictionary props) : this()
			{
				if (props != null)
				{
					id = uint.Parse(props["id"].ToString());
					string text = props["name"].ToString();
					if (string.IsNullOrEmpty(text))
					{
						text = "WoodLord" + id;
					}
					name = text;
					value = uint.Parse(props["score"].ToString());
					number = uint.Parse(props["number"].ToString());
				}
			}
		}

		public class Scores
		{
			private List<Score> scores;

			private Score bestScore;

			private Score myScore;

			public Scores()
			{
				scores = new List<Score>();
			}

			public void Setup(IDictionary props)
			{
				if (props == null)
				{
					return;
				}
				scores.Clear();
				bestScore = new Score(props["best"] as IDictionary);
				myScore = new Score(props["my"] as IDictionary);
				IList list = props["scores"] as IList;
				foreach (IDictionary item in list)
				{
					scores.Add(new Score(item));
				}
			}

			public Score GetBestScore()
			{
				return bestScore;
			}

			public Score GetMyScore()
			{
				return myScore;
			}

			public List<Score> GetList()
			{
				return scores;
			}
		}

		public uint id;

		public string tmpName = string.Empty;

		private string _username = string.Empty;

		public bool isNew;

		public bool dataSent;

		private uint _operationId;

		private bool _operationUpdated;

		public bool isWarning;

		public bool isBan;

		public uint slotId;

		public Properties properties;

		public Slots slots;

		public Scores scores;

		public string username
		{
			get
			{
				if (string.IsNullOrEmpty(_username))
				{
					_username = PlayerPrefsExt.GetString("userName", string.Empty);
				}
				return _username;
			}
			set
			{
				_username = value;
			}
		}

		public uint operationId
		{
			get
			{
				return _operationId;
			}
			private set
			{
				_operationId = value;
				_operationUpdated = true;
			}
		}

		public User()
		{
			properties = new Properties();
			slots = new Slots();
			scores = new Scores();
			_operationId = (uint)PlayerPrefs.GetInt("MEService.lastoid", 0);
		}

		public void UpdateOID()
		{
			if (_operationUpdated)
			{
				PlayerPrefs.SetInt("MEService.lastoid", (int)_operationId);
			}
		}

		public void Setup(uint id, bool isNew)
		{
			this.id = id;
			this.isNew = isNew;
		}

		public void Setup(IDictionary json)
		{
			_operationUpdated = false;
			if (json != null)
			{
				if (json["user"] is IDictionary dictionary)
				{
					id = uint.Parse(dictionary["id"].ToString());
					isNew = int.Parse(dictionary["new"].ToString()) == 1;
					username = dictionary["name"].ToString();
					dataSent = int.Parse(dictionary["ds"].ToString()) == 1;
					operationId = uint.Parse(dictionary["operationid"].ToString());
					isWarning = int.Parse(dictionary["warning"].ToString()) == 1;
					isBan = int.Parse(dictionary["ban"].ToString()) == 1;
					slotId = uint.Parse(dictionary["slotid"].ToString());
					properties.Setup(json["info"] as IList);
					slots.Setup(dictionary["slots"] as IList);
				}
				if (json.Contains("scores") && json["scores"] is IDictionary props)
				{
					scores.Setup(props);
				}
			}
			else if (Service.user == null)
			{
				Service.user = new User();
			}
		}

		public override string ToString()
		{
			return "User { ID: " + id + "; Name: " + username + "; New: " + isNew + "; Data sent: " + dataSent + "; OperationID: " + operationId + "; SlotID: " + slotId + "; Ban: " + isBan + "; Warning: " + isWarning + " }";
		}
	}
}
