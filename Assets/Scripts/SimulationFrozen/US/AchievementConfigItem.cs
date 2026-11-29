using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class AchievementConfigItem : LocalizationSystem
{
	public string icon;

	public string key;

	public int level;

	public int levelMapId;

	public AchievementConfigItemOnEvent onEvent;

	public bool separator;

	public bool headerOnly;

	public AchievementConfigItem()
	{
		icon = string.Empty;
		key = string.Empty;
	}

	public virtual string getIcon()
	{
		return (!(key == string.Empty)) ? icon : null;
	}

	public virtual string getDescription()
	{
		return (!(key == string.Empty)) ? text : string.Empty;
	}

	public virtual string getTitle()
	{
		return (!(key == string.Empty)) ? title : string.Empty;
	}

	public virtual int getLevelMapId()
	{
		return (!(key == string.Empty)) ? levelMapId : 0;
	}

	public virtual int getLevel()
	{
		return (!(key == string.Empty)) ? level : 0;
	}

	public virtual void make(int playerId)
	{
		if (GameCenter.isPlayerAuthenticated())
		{
			GameCenter.reportAchievement(key, 100f);
		}
	}

	public virtual void OnDrawGizmos()
	{
		Gizmos.color = Color.black;
		float a = 0.5f;
		Color color = Gizmos.color;
		float num = (color.a = a);
		Color color2 = (Gizmos.color = color);
		if (separator)
		{
			Gizmos.DrawCube(transform.position + new Vector3(5.5f, 0f, 0f), new Vector3(15f, 0.5f, 0.5f));
		}
		else
		{
			Gizmos.DrawCube(transform.position + new Vector3(-2f, 0f, 0f), new Vector3(0.5f, 0.5f, 0.5f));
		}
	}

	public virtual void Main()
	{
	}
}
