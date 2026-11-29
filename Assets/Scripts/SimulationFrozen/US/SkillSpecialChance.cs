using System;
using System.Collections;

[Serializable]
public class SkillSpecialChance
{
	private Hashtable hash;

	public SkillSpecialChance()
	{
		hash = new Hashtable();
	}

	public virtual void setValue(string name, bool value)
	{
		hash.Add(name, value);
	}

	public virtual object getValue(string name)
	{
		return hash[name];
	}
}
