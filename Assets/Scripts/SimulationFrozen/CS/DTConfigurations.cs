using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

public class DTConfigurations : MonoBehaviour
{
	public enum TextureSize
	{
		_32 = 0x20,
		_64 = 0x40,
		_128 = 0x80,
		_256 = 0x100,
		_512 = 0x200,
		_1024 = 0x400,
		_2048 = 0x800,
		_4096 = 0x1000
	}

	public enum ConfigurationMode
	{
		Any,
		EditorModeOnly,
		PlayerModeOnly
	}

	[Serializable]
	public class ConfigurationPlatform
	{
		public bool active = true;

		public string name;

		public string folderName;

		public string fileName;

		public ConfigurationMode mode;
	}

	[Serializable]
	public class Configuration
	{
		[Serializable]
		public class ConfigurationRestrictions
		{
			public List<ConfigurationScreen> screens;

			public bool IsGood()
			{
				foreach (ConfigurationScreen screen in screens)
				{
					if (!screen.IsGood())
					{
						return false;
					}
				}
				return true;
			}
		}

		[Serializable]
		public class ConfigurationScreen
		{
			public bool checkMemorySize;

			public int minSystemMemorySize;

			public int maxSystemMemorySize;

			public bool checkDpi;

			public bool checkWidth;

			public bool checkHeight;

			public int widthFrom;

			public int heightFrom;

			public int dpiFrom;

			public int widthTo;

			public int heightTo;

			public int dpiTo;

			public bool IsGood()
			{
				int systemMemorySize = SystemInfo.systemMemorySize;
				if (((systemMemorySize >= minSystemMemorySize && systemMemorySize <= maxSystemMemorySize) || !checkMemorySize) && (Screen.width >= widthFrom || !checkWidth) && (Screen.height >= heightFrom || !checkHeight) && (Screen.dpi >= (float)dpiFrom || !checkDpi) && (Screen.width <= widthTo || !checkWidth) && (Screen.height <= heightTo || !checkHeight) && (Screen.dpi <= (float)dpiTo || !checkDpi))
				{
					return true;
				}
				return false;
			}
		}

		public string name;

		public string platform;

		public ConfigurationRestrictions restrictions;

		public List<Item> items = new List<Item>();

		public bool IsGood(DTConfigurations c)
		{
			ConfigurationPlatform configurationPlatform = c.GetPlatform(platform);
			if ((configurationPlatform.mode == ConfigurationMode.Any || (configurationPlatform.mode == ConfigurationMode.EditorModeOnly && Application.isEditor) || (configurationPlatform.mode == ConfigurationMode.PlayerModeOnly && !Application.isEditor)) && restrictions.IsGood())
			{
				return true;
			}
			return false;
		}
	}

	[Serializable]
	public class Item
	{
		public string uid;

		public string pathSource;

		public string path;

		public string originalName;

		public UnityEngine.Object resource;

		public TextureSize size;

		public TextureFormat format;

		public Item()
		{
		}

		public Item(TextureSize size, TextureFormat format)
		{
			this.size = size;
			this.format = format;
		}
	}

	public List<ConfigurationPlatform> platforms;

	public List<Configuration> configurations;

	private new Configuration active;

	private DTLoader loader;

	public ConfigurationPlatform GetPlatform(string name)
	{
		foreach (ConfigurationPlatform platform in platforms)
		{
			if (platform.active && platform.name == name)
			{
				return platform;
			}
		}
		return null;
	}

	public static string GetPath()
	{
		string dataPath = Application.dataPath;
		string text = dataPath + "/StreamingAssets";
		switch (Application.platform)
		{
		case RuntimePlatform.Android:
			text = "jar:file://" + dataPath + "!/assets";
			break;
		case RuntimePlatform.IPhonePlayer:
			text = dataPath + "/Raw";
			break;
		}
		return text + "/dtsources";
	}

	public void SetConfigurationAuto(DTLoader loader)
	{
		this.loader = loader;
		active = getGoodConfiguration();
		loadActiveConfiguration();
	}

	private Configuration getGoodConfiguration()
	{
		foreach (Configuration configuration in configurations)
		{
			if (configuration.IsGood(this))
			{
				return configuration;
			}
		}
		return null;
	}

	public void SetConfiguration(int cid)
	{
		active = null;
		if (cid != 0 && configurations.Count != 0)
		{
			active = configurations[cid - 1];
		}
	}

	public void SetConfiguration(string name)
	{
		active = null;
		foreach (Configuration configuration in configurations)
		{
			if (configuration.name == name)
			{
				active = configuration;
			}
		}
		loadActiveConfiguration();
	}

	private void loadActiveConfiguration()
	{
		if (active != null && PlayerPrefs.GetInt("CNFCount", 0) <= 0)
		{
			PlayerPrefs.SetInt("CNFCount", PlayerPrefs.GetInt("CNFCount", 0) + 1);
			string path = GetPath();
			ConfigurationPlatform platform = GetPlatform(active.platform);
			if (platform != null)
			{
				string path2 = path + "/" + platform.folderName + "/" + platform.fileName + ".unity3d";
				loader.StartCoroutine(getFile(path, path2));
			}
		}
	}

	private IEnumerator getFile(string dir, string path)
	{
		WWW www = WWW.LoadFromCacheOrDownload(path, 1);
		while (!www.isDone)
		{
			yield return false;
		}
		AssetBundle bundle = www.assetBundle;
		if (bundle != null)
		{
			Debug.Log("Loading Configuration: " + active.name);
			UnityEngine.Object[] objs = bundle.LoadAll();
			UnityEngine.Object[] array = objs;
			foreach (UnityEngine.Object obj in array)
			{
				if (obj is TextAsset)
				{
					LoadAsset(obj);
				}
			}
			bundle.Unload(unloadAllLoadedObjects: false);
		}
		else
		{
			Debug.LogWarning("[Not Found] " + path);
		}
	}

	private void deleteAllConfigurations(string path)
	{
		Directory.Delete(path, recursive: true);
	}

	public Item GetItem(Texture2D texture, string path)
	{
		foreach (Item item in active.items)
		{
			if (item.originalName == texture.name && item.pathSource == path)
			{
				return item;
			}
		}
		return null;
	}

	public Item[] GetActiveItems()
	{
		return active.items.ToArray();
	}

	public void LoadAsset(UnityEngine.Object obj)
	{
		foreach (Item item in active.items)
		{
			if (!(item.uid == obj.name))
			{
				continue;
			}
			TextAsset textAsset = obj as TextAsset;
			Texture2D texture2D = item.resource as Texture2D;
			if (texture2D != null && textAsset != null)
			{
				byte[] bytes = textAsset.bytes;
				texture2D.LoadImage(bytes);
				if (item.format == TextureFormat.RGB24 || item.format == TextureFormat.RGB565 || item.format == TextureFormat.ARGB32 || item.format == TextureFormat.ARGB4444 || item.format == TextureFormat.RGBA4444 || item.format == TextureFormat.RGBA32)
				{
					texture2D.Compress(highQuality: false);
				}
				else
				{
					texture2D.Compress(highQuality: true);
				}
				texture2D.Apply(updateMipmaps: true, makeNoLongerReadable: true);
				item.resource = null;
				Resources.UnloadAsset(texture2D);
			}
			else
			{
				Debug.LogWarning("[Unpack Error] " + item.pathSource + ": ");
				if (texture2D != null)
				{
					Debug.LogWarning("[Texture2D] " + texture2D.name);
				}
				if (textAsset != null)
				{
					Debug.LogWarning("[TextAsset] " + textAsset.name);
				}
			}
			Resources.UnloadAsset(textAsset);
			break;
		}
	}
}
