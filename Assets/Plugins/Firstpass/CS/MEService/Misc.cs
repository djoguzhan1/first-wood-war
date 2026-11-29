using System;
using System.Collections;
using System.Security.Cryptography;
using System.Text;
using MiniJSON;
namespace MEService
{
	public static class Misc
	{
		public static string GenerateHash(string input)
		{
			UTF8Encoding uTF8Encoding = new UTF8Encoding();
			byte[] bytes = uTF8Encoding.GetBytes(input + Config.SecretKey);
			MD5CryptoServiceProvider mD5CryptoServiceProvider = new MD5CryptoServiceProvider();
			byte[] array = mD5CryptoServiceProvider.ComputeHash(bytes);
			string text = string.Empty;
			for (int i = 0; i < array.Length; i++)
			{
				text += Convert.ToString(array[i], 16).PadLeft(2, '0');
			}
			return text.PadLeft(32, '0');
		}

		public static IDictionary ParseJson(string response)
		{
			return (IDictionary)Json.Deserialize(response);
		}

		public static bool CheckAnswer(string response)
		{
			string[] array = response.Split("\n"[0]);
			string text = array[0];
			string input = array[1];
			if (text == GenerateHash(input))
			{
				return true;
			}
			return false;
		}

		public static string GetAnswerText(string response)
		{
			string[] array = response.Split("\n"[0]);
			if (array != null && array.Length == 2)
			{
				return array[1];
			}
			return string.Empty;
		}

		public static string GetSlotKey(uint slotId, string key)
		{
			return slotId + "." + key;
		}

		public static string GetSlotKey(uint slotId, string key, int itemNumber)
		{
			return slotId.ToString() + "." + key + "." + itemNumber;
		}
	}
}
